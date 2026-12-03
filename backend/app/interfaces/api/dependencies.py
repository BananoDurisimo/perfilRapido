"""Inyección de dependencias de la API: arma los casos de uso con su infraestructura."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated
from urllib.parse import quote

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.analysis.analizar import ServicioAnalisis
from app.application.audit.consulta import ServicioConsultaAuditoria
from app.application.candidates.cuenta import ServicioCuentaCandidato
from app.application.candidates.hoja_de_vida import ValidadorHojaDeVida
from app.application.candidates.perfil import ServicioPerfil
from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.application.users.administracion import ServicioAdministracionUsuarios
from app.application.users.recuperacion import ServicioRecuperacion
from app.application.users.registro import ServicioRegistro
from app.application.users.sesion import ServicioSesion
from app.application.vacancies.gestion import ServicioVacantes
from app.application.vacancies.traduccion import ServicioTraduccionVacantes
from app.domain.analysis.ports import ProveedorIA
from app.domain.users.ports import EnviadorCorreo, LimitadorIntentos
from app.infrastructure.ai.claude import ClienteClaude, ProveedorNoConfigurado
from app.infrastructure.ai.simulado import ProveedorSimulado
from app.infrastructure.anonymization.anonimizador import Anonimizador
from app.infrastructure.database.repositorio_analisis import RepositorioAnalisisSQL
from app.infrastructure.database.repositorio_auditoria import (
    AuditorSQL,
    RepositorioAuditoriaSQL,
)
from app.infrastructure.database.repositorio_candidatos import RepositorioCandidatosSQL
from app.infrastructure.database.repositorio_postulaciones import (
    RepositorioPostulacionesSQL,
)
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.repositorio_vacantes import RepositorioVacantesSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.documents.extractor import ExtractorDocumentos
from app.infrastructure.documents.tipo_archivo import DetectorFiletype
from app.infrastructure.email.archivo import EnviadorArchivo
from app.infrastructure.email.brevo import EnviadorBrevo
from app.infrastructure.email.consola import EnviadorConsola
from app.infrastructure.reloj import RelojSistema
from app.infrastructure.security.contrasenas import HasherArgon2
from app.infrastructure.security.jwt_acceso import EmisorJWT
from app.infrastructure.security.limite_intentos import LimitadorEnMemoria
from app.infrastructure.security.tokens import GeneradorTokensSeguro
from app.interfaces.api.config import Configuracion, leer_configuracion


@lru_cache(maxsize=1)
def obtener_configuracion() -> Configuracion:
    return leer_configuracion()


@lru_cache(maxsize=1)
def obtener_enviador_correo() -> EnviadorCorreo:
    config = obtener_configuracion()
    if config.correo_simulado_archivo:
        return EnviadorArchivo(config.correo_simulado_archivo)
    if config.brevo_api_key:
        return EnviadorBrevo(config.brevo_api_key, config.brevo_remitente)
    return EnviadorConsola()


def obtener_servicio_registro(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    correo: Annotated[EnviadorCorreo, Depends(obtener_enviador_correo)],
) -> ServicioRegistro:
    url_frontend = obtener_configuracion().url_frontend
    return ServicioRegistro(
        repositorio=RepositorioUsuariosSQL(sesion),
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        correo=correo,
        reloj=RelojSistema(),
        construir_enlace=lambda token: f"{url_frontend}/verificar-correo?token={quote(token)}",
        auditor=AuditorSQL(sesion),
    )


def obtener_servicio_recuperacion(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    correo: Annotated[EnviadorCorreo, Depends(obtener_enviador_correo)],
) -> ServicioRecuperacion:
    url_frontend = obtener_configuracion().url_frontend
    return ServicioRecuperacion(
        repositorio=RepositorioUsuariosSQL(sesion),
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        correo=correo,
        reloj=RelojSistema(),
        construir_enlace=lambda token: (
            f"{url_frontend}/restablecer-contrasena?token={quote(token)}"
        ),
    )


# --- Sesión (T07) ---


@lru_cache(maxsize=1)
def obtener_emisor_jwt() -> EmisorJWT:
    return EmisorJWT(obtener_configuracion().jwt_secret)


def obtener_servicio_sesion(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    emisor: Annotated[EmisorJWT, Depends(obtener_emisor_jwt)],
) -> ServicioSesion:
    return ServicioSesion(
        repositorio=RepositorioUsuariosSQL(sesion),
        hasher=HasherArgon2(),
        tokens=GeneradorTokensSeguro(),
        emisor=emisor,
        reloj=RelojSistema(),
    )


def obtener_repositorio_usuarios(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> RepositorioUsuariosSQL:
    return RepositorioUsuariosSQL(sesion)


@dataclass(frozen=True)
class Limitadores:
    """Límites de intentos (RNF-02). Se comparten entre peticiones del mismo proceso."""

    # Fallos de inicio de sesión: 5 por correo y 20 por IP cada 15 minutos.
    login_correo: LimitadorIntentos
    login_ip: LimitadorIntentos
    # Registro, reenvío de enlaces y solicitudes de recuperación: 5 por IP cada hora.
    registro_ip: LimitadorIntentos
    # Restablecimientos con enlace inválido: 10 por IP cada hora.
    restablecer_ip: LimitadorIntentos


@lru_cache(maxsize=1)
def obtener_limitadores() -> Limitadores:
    return Limitadores(
        login_correo=LimitadorEnMemoria(maximo=5, ventana_segundos=15 * 60),
        login_ip=LimitadorEnMemoria(maximo=20, ventana_segundos=15 * 60),
        registro_ip=LimitadorEnMemoria(maximo=5, ventana_segundos=60 * 60),
        restablecer_ip=LimitadorEnMemoria(maximo=10, ventana_segundos=60 * 60),
    )


# --- Administración de usuarios (T09) ---


def obtener_servicio_administracion(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioAdministracionUsuarios:
    return ServicioAdministracionUsuarios(
        RepositorioUsuariosSQL(sesion), HasherArgon2(), AuditorSQL(sesion)
    )


# --- Vacantes (T10) ---


def obtener_servicio_vacantes(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioVacantes:
    return ServicioVacantes(RepositorioVacantesSQL(sesion), RepositorioCandidatosSQL(sesion))


# --- Hoja de vida (T11) ---


def obtener_validador_hoja_de_vida() -> ValidadorHojaDeVida:
    return ValidadorHojaDeVida(DetectorFiletype())


def obtener_servicio_perfil(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    validador: Annotated[ValidadorHojaDeVida, Depends(obtener_validador_hoja_de_vida)],
) -> ServicioPerfil:
    return ServicioPerfil(
        repositorio=RepositorioCandidatosSQL(sesion),
        validador=validador,
        extractor=ExtractorDocumentos(),
        filtro=Anonimizador(),
        reloj=RelojSistema(),
        auditor=AuditorSQL(sesion),
    )


def obtener_servicio_cuenta_candidato(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioCuentaCandidato:
    # Los repositorios comparten la sesión: todo se confirma en una sola transacción.
    return ServicioCuentaCandidato(
        RepositorioUsuariosSQL(sesion),
        RepositorioCandidatosSQL(sesion),
        HasherArgon2(),
        AuditorSQL(sesion),
    )


# --- Postulaciones (T15) ---


def obtener_servicio_postulaciones(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    correo: Annotated[EnviadorCorreo, Depends(obtener_enviador_correo)],
) -> ServicioPostulaciones:
    return ServicioPostulaciones(
        postulaciones=RepositorioPostulacionesSQL(sesion),
        candidatos=RepositorioCandidatosSQL(sesion),
        vacantes=RepositorioVacantesSQL(sesion),
        auditor=AuditorSQL(sesion),
        reloj=RelojSistema(),
        notificador=correo,
        enlace_postulaciones=f"{obtener_configuracion().url_frontend}/postulaciones",
    )


# --- Análisis con IA (T16) ---


@lru_cache(maxsize=1)
def obtener_proveedor_ia() -> ProveedorIA:
    config = obtener_configuracion()
    if config.proveedor_ia == "simulado":
        return ProveedorSimulado()
    if not config.anthropic_api_key:
        return ProveedorNoConfigurado()
    return ClienteClaude(config.anthropic_api_key, config.modelo_claude)


def crear_servicio_analisis(sesion: Session, proveedor: ProveedorIA) -> ServicioAnalisis:
    return ServicioAnalisis(RepositorioAnalisisSQL(sesion), proveedor, Anonimizador())


def crear_servicio_traduccion(
    sesion: Session, proveedor: ProveedorIA
) -> ServicioTraduccionVacantes:
    return ServicioTraduccionVacantes(RepositorioVacantesSQL(sesion), proveedor)


def obtener_servicio_analisis(
    sesion: Annotated[Session, Depends(obtener_sesion)],
    proveedor: Annotated[ProveedorIA, Depends(obtener_proveedor_ia)],
) -> ServicioAnalisis:
    return crear_servicio_analisis(sesion, proveedor)


# --- Auditoría (T18) ---


def obtener_servicio_consulta_auditoria(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioConsultaAuditoria:
    return ServicioConsultaAuditoria(RepositorioAuditoriaSQL(sesion))
