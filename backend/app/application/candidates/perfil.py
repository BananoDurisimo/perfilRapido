"""Procesamiento de la hoja de vida y perfil del candidato (T12: RF-09).

Flujo de `procesar_hoja_de_vida`:

1. Valida el archivo (T11).
2. Extrae el texto visible; el texto oculto o en blanco se excluye (CP-15).
3. Excluye las líneas que intentan dar instrucciones a la IA (Constitución 5.2).
4. Estructura formación, experiencia, certificaciones y habilidades.
5. Quita los atributos protegidos de cada sección **antes de guardar** (CP-08).
6. Guarda el perfil, con `requiere_revision` si hubo texto oculto o instrucciones, y
   actualiza `fecha_ultima_actividad` (editar el perfil es actividad).

El archivo original solo vive en memoria durante la petición: no se guarda en disco
ni en la base, así que al terminar queda eliminado.
"""

import logging

from app.application.candidates.estructuracion import estructurar
from app.application.candidates.hoja_de_vida import ValidadorHojaDeVida
from app.domain.candidates.entities import DatosPerfil, Perfil
from app.domain.candidates.errors import ArchivoDanado
from app.domain.candidates.ports import (
    ExtractorTexto,
    FiltroAtributosProtegidos,
    RepositorioCandidatos,
)
from app.domain.errors import ErrorDominio, TipoError
from app.domain.users.ports import Reloj

logger = logging.getLogger("perfilrapido.candidatos")


class PerfilNoEncontrado(ErrorDominio):
    tipo = TipoError.NO_ENCONTRADO

    def __init__(self) -> None:
        super().__init__("PERFIL_NO_ENCONTRADO", "No se encontró el perfil del candidato.")


class ServicioPerfil:
    def __init__(
        self,
        repositorio: RepositorioCandidatos,
        validador: ValidadorHojaDeVida,
        extractor: ExtractorTexto,
        filtro: FiltroAtributosProtegidos,
        reloj: Reloj,
    ) -> None:
        self._repo = repositorio
        self._validador = validador
        self._extractor = extractor
        self._filtro = filtro
        self._reloj = reloj

    def procesar_hoja_de_vida(self, usuario_id: int, nombre: str, contenido: bytes) -> Perfil:
        if self._repo.obtener_perfil(usuario_id) is None:
            raise PerfilNoEncontrado()
        archivo = self._validador.validar(nombre, contenido)
        extraido = self._extractor.extraer(archivo)
        if not extraido.texto:
            raise ArchivoDanado()

        estructura = estructurar(extraido.texto, self._repo.habilidades_del_catalogo())
        datos = DatosPerfil(
            telefono=estructura.telefono,
            formacion=self._seccion(estructura.formacion),
            experiencia=self._seccion(estructura.experiencia),
            certificaciones=self._seccion(estructura.certificaciones),
            habilidades=[
                h for h in estructura.habilidades if self._filtro.filtrar_atributos_protegidos(h)
            ],
        )
        requiere_revision = extraido.hubo_texto_oculto or estructura.hubo_instrucciones
        ahora = self._reloj.ahora()
        perfil = self._repo.guardar_perfil(usuario_id, datos, requiere_revision, ahora, ahora)
        self._repo.confirmar()
        logger.info(
            "Hoja de vida procesada usuario_id=%s requiere_revision=%s habilidades=%s",
            usuario_id,
            requiere_revision,
            len(datos.habilidades),
        )
        return perfil

    def obtener(self, usuario_id: int) -> Perfil:
        perfil = self._repo.obtener_perfil(usuario_id)
        if perfil is None:
            raise PerfilNoEncontrado()
        return perfil

    def _seccion(self, lineas: list[str]) -> str | None:
        texto = self._filtro.filtrar_atributos_protegidos("\n".join(lineas))
        return texto or None
