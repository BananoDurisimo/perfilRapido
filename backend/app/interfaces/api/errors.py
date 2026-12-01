"""Formato único de errores de la API (Constitución, sección 3.3; PROJECT_SPEC, sección 18).

Toda respuesta de error tiene la forma::

    {"error": {"code": "...", "message": "...", "trace_id": "..."}}

- ``code``: identificador estable para el frontend (por ejemplo ``NOT_FOUND``).
- ``message``: texto legible en español, sin trazas internas ni datos personales.
- ``trace_id``: identificador para cruzar la respuesta con los logs; también va en la
  cabecera ``X-Trace-Id``.

Los logs registran el tipo de error, la ruta y el ``trace_id``, pero nunca el mensaje de la
excepción ni los valores recibidos, porque pueden contener datos personales.
"""

import logging
import traceback
import uuid
from http import HTTPStatus
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("perfilrapido.api.errors")

TRACE_ID_HEADER = "X-Trace-Id"

INTERNAL_ERROR_MESSAGE = "Ocurrió un error inesperado. Intenta de nuevo más tarde."
VALIDATION_ERROR_MESSAGE = "Los datos enviados no son válidos."

# Mensajes genéricos para los errores HTTP que no lanza la lógica de negocio
# (ruta inexistente, método no permitido, etc.).
_HTTP_ERRORS: dict[int, tuple[str, str]] = {
    400: ("BAD_REQUEST", "La solicitud no es válida."),
    401: ("UNAUTHORIZED", "Debes iniciar sesión para continuar."),
    403: ("FORBIDDEN", "No tienes permisos para realizar esta acción."),
    404: ("NOT_FOUND", "El recurso solicitado no existe."),
    405: ("METHOD_NOT_ALLOWED", "La operación no está permitida."),
    409: ("CONFLICT", "La operación entra en conflicto con el estado actual."),
    413: ("PAYLOAD_TOO_LARGE", "El contenido enviado es demasiado grande."),
    429: ("TOO_MANY_REQUESTS", "Demasiados intentos. Intenta de nuevo más tarde."),
}


class AppError(Exception):
    """Error controlado de la aplicación.

    Los casos de uso lanzan este error cuando una regla de negocio no se cumple. El
    mensaje se muestra al usuario, así que debe ser comprensible y no incluir datos
    personales.
    """

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        super().__init__(code)
        self.code = code
        self.message = message
        self.status_code = status_code


def new_trace_id() -> str:
    """Genera un identificador de traza único para una respuesta de error."""
    return uuid.uuid4().hex


def error_response(
    status_code: int,
    code: str,
    message: str,
    trace_id: str,
    details: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    """Construye la respuesta JSON con el formato único de errores."""
    error: dict[str, Any] = {"code": code, "message": message, "trace_id": trace_id}
    if details:
        error["details"] = details
    return JSONResponse(
        status_code=status_code,
        content={"error": error},
        headers={TRACE_ID_HEADER: trace_id},
    )


def _error_location(exc: BaseException) -> str:
    """Devuelve archivo y línea donde se originó el error, sin valores de variables."""
    frames = traceback.extract_tb(exc.__traceback__)
    if not frames:
        return "desconocida"
    last = frames[-1]
    return f"{Path(last.filename).name}:{last.lineno}"


async def _handle_app_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    trace_id = new_trace_id()
    logger.info(
        "Error controlado %s en %s %s [trace_id=%s]",
        exc.code,
        request.method,
        request.url.path,
        trace_id,
    )
    return error_response(exc.status_code, exc.code, exc.message, trace_id)


async def _handle_validation_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    trace_id = new_trace_id()
    # Solo se devuelven el campo y el tipo de error; nunca el valor recibido.
    details = [
        {
            "field": ".".join(str(part) for part in error["loc"] if part != "body"),
            "type": error["type"],
        }
        for error in exc.errors()
    ]
    logger.info(
        "Datos no válidos en %s %s [trace_id=%s]", request.method, request.url.path, trace_id
    )
    return error_response(422, "VALIDATION_ERROR", VALIDATION_ERROR_MESSAGE, trace_id, details)


async def _handle_http_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    trace_id = new_trace_id()
    default_code = HTTPStatus(exc.status_code).phrase.upper().replace(" ", "_")
    code, message = _HTTP_ERRORS.get(
        exc.status_code, (default_code, "La solicitud no se pudo completar.")
    )
    logger.info(
        "Error HTTP %s en %s %s [trace_id=%s]",
        exc.status_code,
        request.method,
        request.url.path,
        trace_id,
    )
    return error_response(exc.status_code, code, message, trace_id)


async def _handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    trace_id = new_trace_id()
    # No se registra str(exc): el mensaje de una excepción puede incluir datos personales.
    logger.error(
        "Error inesperado %s en %s %s (origen %s) [trace_id=%s]",
        type(exc).__name__,
        request.method,
        request.url.path,
        _error_location(exc),
        trace_id,
    )
    return error_response(500, "INTERNAL_ERROR", INTERNAL_ERROR_MESSAGE, trace_id)


def register_error_handlers(app: FastAPI) -> None:
    """Registra los manejadores que aplican el formato único a todos los errores."""
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)
    app.add_exception_handler(Exception, _handle_unexpected_error)
