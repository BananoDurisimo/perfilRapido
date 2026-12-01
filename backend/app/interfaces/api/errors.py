"""Formato único de errores y logs sin datos personales (T05).

Todas las respuestas de error de la API tienen la forma:

    {"error": {"codigo": "...", "mensaje": "...", "traza_id": "..."}}

Reglas (Constitución 3.3 y PROJECT_SPEC.md sección 18):

- Ningún error expone trazas internas ni datos personales.
- Los errores de validación indican qué campos fallaron, pero no los valores enviados.
- Los errores inesperados se registran con la traza del código (archivo, línea y función),
  sin el mensaje de la excepción, que puede contener datos (por ejemplo, un correo duplicado
  en un error de base de datos).
- Cada petición recibe un identificador de traza que se devuelve en la cabecera X-Traza-Id
  y en el cuerpo del error, para relacionar la respuesta con el log.
"""

import logging
import re
import traceback
import uuid
from collections.abc import Awaitable, Callable
from http import HTTPStatus
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.errors import DemasiadosIntentos, ErrorDominio, TipoError

CABECERA_TRAZA = "X-Traza-Id"

logger = logging.getLogger("perfilrapido.errores")


class ErrorAplicacion(Exception):
    """Error controlado: los casos de uso lo lanzan con un código y un mensaje legible.

    El mensaje se muestra al usuario, por lo que nunca debe incluir datos personales.
    """

    def __init__(self, codigo: str, mensaje: str, estado_http: int = 400) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.estado_http = estado_http


# Códigos para los errores HTTP genéricos (rutas inexistentes, métodos no permitidos, etc.).
_CODIGOS_HTTP = {
    400: ("SOLICITUD_INVALIDA", "La solicitud no es válida."),
    401: ("NO_AUTENTICADO", "Debe iniciar sesión."),
    403: ("ACCESO_DENEGADO", "No tiene permiso para realizar esta acción."),
    404: ("NO_ENCONTRADO", "El recurso solicitado no existe."),
    405: ("METODO_NO_PERMITIDO", "El método no está permitido para este recurso."),
    413: ("CONTENIDO_DEMASIADO_GRANDE", "El contenido enviado es demasiado grande."),
    429: ("DEMASIADOS_INTENTOS", "Demasiados intentos. Intente de nuevo más tarde."),
}


def _traza_id(request: Request) -> str:
    return getattr(request.state, "traza_id", None) or uuid.uuid4().hex


def respuesta_error(
    request: Request,
    estado_http: int,
    codigo: str,
    mensaje: str,
    cabeceras: dict[str, str] | None = None,
    **extra: object,
) -> JSONResponse:
    traza_id = _traza_id(request)
    cuerpo: dict[str, object] = {"codigo": codigo, "mensaje": mensaje, "traza_id": traza_id}
    cuerpo.update(extra)
    return JSONResponse(
        status_code=estado_http,
        content={"error": cuerpo},
        headers={CABECERA_TRAZA: traza_id, **(cabeceras or {})},
    )


async def _error_aplicacion(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, ErrorAplicacion)
    logger.info(
        "Error controlado %s (%s) traza=%s",
        exc.codigo,
        exc.estado_http,
        _traza_id(request),
    )
    return respuesta_error(request, exc.estado_http, exc.codigo, exc.mensaje)


_ESTADO_POR_TIPO = {
    TipoError.VALIDACION: 400,
    TipoError.CONFLICTO: 409,
    TipoError.NO_ENCONTRADO: 404,
    TipoError.NO_AUTENTICADO: 401,
    TipoError.ACCESO_DENEGADO: 403,
    TipoError.SERVICIO_EXTERNO: 503,
    TipoError.DEMASIADOS_INTENTOS: 429,
}


async def _error_dominio(request: Request, exc: Exception) -> JSONResponse:
    """Errores que lanzan los casos de uso (app.domain.errors.ErrorDominio)."""
    assert isinstance(exc, ErrorDominio)
    estado = _ESTADO_POR_TIPO[exc.tipo]
    logger.info("Error de dominio %s (%s) traza=%s", exc.codigo, estado, _traza_id(request))
    cabeceras = None
    if isinstance(exc, DemasiadosIntentos):
        cabeceras = {"Retry-After": str(exc.reintentar_en_segundos)}
    return respuesta_error(request, estado, exc.codigo, exc.mensaje, cabeceras)


async def _error_http(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    codigo, mensaje = _CODIGOS_HTTP.get(
        exc.status_code, ("ERROR_HTTP", HTTPStatus(exc.status_code).phrase)
    )
    return respuesta_error(request, exc.status_code, codigo, mensaje)


async def _error_validacion(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    # Solo la ubicación del campo, nunca el valor recibido (puede ser un dato personal).
    campos = sorted({".".join(str(parte) for parte in error["loc"]) for error in exc.errors()})
    return respuesta_error(
        request,
        422,
        "DATOS_INVALIDOS",
        "Los datos enviados no son válidos.",
        campos=campos,
    )


async def _error_inesperado(request: Request, exc: Exception) -> JSONResponse:
    traza_id = _traza_id(request)
    marcos = traceback.extract_tb(exc.__traceback__)
    # Los 3 marcos más internos, como carpeta/archivo:línea función.
    ubicacion = " <- ".join(
        f"{Path(marco.filename).parent.name}/{Path(marco.filename).name}:{marco.lineno} "
        f"{marco.name}"
        for marco in reversed(marcos[-3:])
    )
    logger.error(
        "Error inesperado %s en %s %s traza=%s en %s",
        type(exc).__name__,
        request.method,
        request.url.path,
        traza_id,
        ubicacion,
    )
    return respuesta_error(
        request,
        500,
        "ERROR_INTERNO",
        "Ocurrió un error inesperado. Intente de nuevo más tarde.",
    )


async def _asignar_traza(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request.state.traza_id = uuid.uuid4().hex
    try:
        respuesta = await call_next(request)
    except Exception as exc:  # noqa: BLE001
        # Se responde aquí: si la excepción llegara al servidor, Uvicorn escribiría la
        # traza completa (con el mensaje, que puede tener datos personales) en su log.
        return await _error_inesperado(request, exc)
    respuesta.headers.setdefault(CABECERA_TRAZA, request.state.traza_id)
    return respuesta


def registrar_manejadores(app: FastAPI) -> None:
    """Conecta el identificador de traza y los manejadores de error a la aplicación."""
    app.middleware("http")(_asignar_traza)
    app.add_exception_handler(ErrorAplicacion, _error_aplicacion)
    app.add_exception_handler(ErrorDominio, _error_dominio)
    app.add_exception_handler(StarletteHTTPException, _error_http)
    app.add_exception_handler(RequestValidationError, _error_validacion)
    app.add_exception_handler(Exception, _error_inesperado)


# --- Logs sin datos personales ---

_PATRONES_SENSIBLES = (
    (re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "[correo]"),
    # Secuencias de 7 o más dígitos (teléfonos y documentos), con espacios o guiones.
    (re.compile(r"(?<!\w)\+?\d(?:[\s-]?\d){6,}(?!\w)"), "[numero]"),
)


def enmascarar(texto: str) -> str:
    for patron, reemplazo in _PATRONES_SENSIBLES:
        texto = patron.sub(reemplazo, texto)
    return texto


class FiltroDatosPersonales(logging.Filter):
    """Segunda barrera: enmascara correos y números largos que lleguen a un log."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = enmascarar(record.getMessage())
        record.args = None
        if record.exc_info:
            # El texto de la excepción puede traer datos personales: se descarta.
            record.exc_info = None
            record.exc_text = None
        return True


def configurar_logs(nivel: int = logging.INFO) -> None:
    """Configura el log de la aplicación con el filtro de datos personales."""
    manejador = logging.StreamHandler()
    manejador.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
    manejador.addFilter(FiltroDatosPersonales())
    raiz = logging.getLogger("perfilrapido")
    raiz.handlers = [manejador]
    raiz.setLevel(nivel)
    raiz.propagate = False
