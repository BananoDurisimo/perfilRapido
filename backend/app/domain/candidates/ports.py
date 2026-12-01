"""Puertos del módulo de candidatos."""

from datetime import datetime
from typing import Protocol

from app.domain.candidates.entities import (
    ArchivoHojaDeVida,
    DatosPerfil,
    Perfil,
    TextoExtraido,
    TipoDocumento,
)


class DetectorTipoArchivo(Protocol):
    def detectar(self, contenido: bytes) -> TipoDocumento | None:
        """Tipo real según el contenido (firma del archivo); None si no es PDF ni DOCX."""
        ...


class ExtractorTexto(Protocol):
    def extraer(self, archivo: ArchivoHojaDeVida) -> TextoExtraido:
        """Lanza ArchivoDanado si el archivo no se puede leer."""
        ...


class FiltroAtributosProtegidos(Protocol):
    def filtrar_atributos_protegidos(self, texto: str) -> str: ...


class RepositorioCandidatos(Protocol):
    def obtener_perfil(self, usuario_id: int) -> Perfil | None: ...

    def guardar_perfil(
        self,
        usuario_id: int,
        datos: DatosPerfil,
        requiere_revision: bool,
        fecha_carga: datetime | None,
        momento: datetime,
    ) -> Perfil:
        """Reemplaza el perfil y las habilidades, y actualiza fecha_ultima_actividad.

        Con fecha_carga None conserva la fecha de carga anterior (corrección manual).
        """
        ...

    def eliminar_cuenta(self, usuario_id: int) -> None:
        """Borra el usuario y, en cascada, todos sus datos de candidato."""
        ...

    def habilidades_del_catalogo(self) -> list[str]:
        """Nombres de las habilidades conocidas (las de las vacantes)."""
        ...

    def confirmar(self) -> None: ...
