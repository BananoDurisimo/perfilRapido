"""Errores del módulo de candidatos (PROJECT_SPEC.md sección 18)."""

from app.domain.errors import ErrorDominio, TipoError


class ArchivoNoPermitido(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self, motivo: str = "Solo se admiten hojas de vida en PDF o DOCX.") -> None:
        super().__init__("ARCHIVO_NO_PERMITIDO", motivo)


class ArchivoDemasiadoGrande(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self) -> None:
        super().__init__("ARCHIVO_DEMASIADO_GRANDE", "La hoja de vida no puede superar 5 MB.")


class ArchivoDanado(ErrorDominio):
    tipo = TipoError.VALIDACION

    def __init__(self) -> None:
        super().__init__(
            "ARCHIVO_DANADO",
            "No se pudo leer la hoja de vida. Verifique que el archivo no esté dañado "
            "ni protegido con contraseña.",
        )
