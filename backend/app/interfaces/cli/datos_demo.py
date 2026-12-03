"""Carga datos de demostración para recorrer el aplicativo (reclutadores, candidatos,
vacantes, postulaciones y análisis).

Solo se ejecuta si está definida DATOS_DEMO_CONTRASENA (mínimo 8 caracteres): es la
contraseña de todas las cuentas de demostración. La contraseña no está en el
repositorio, que es público. Es idempotente: si la reclutadora de demostración ya
existe, no hace nada.

Los perfiles son ficticios y no tienen datos sensibles. Los análisis se generan con el
proveedor de IA configurado (PROVEEDOR_IA / ANTHROPIC_API_KEY); si no está disponible,
quedan con error y se pueden reintentar desde la postulación.

    python -m app.interfaces.cli.datos_demo
"""

import os
from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta

from app.application.job_applications.postulaciones import ServicioPostulaciones
from app.application.vacancies.gestion import ServicioVacantes
from app.domain.candidates.entities import DatosPerfil
from app.domain.job_applications.entities import Encuentro, EstadoPostulacion
from app.domain.users.entities import VERSION_POLITICA_DATOS, NombreRol
from app.domain.vacancies.entities import (
    DatosVacante,
    Jornada,
    Modalidad,
    Requisito,
    TipoContrato,
)
from app.entorno import cargar_archivo_env
from app.infrastructure.database.repositorio_auditoria import AuditorSQL
from app.infrastructure.database.repositorio_candidatos import RepositorioCandidatosSQL
from app.infrastructure.database.repositorio_postulaciones import RepositorioPostulacionesSQL
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.repositorio_vacantes import RepositorioVacantesSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.reloj import RelojSistema
from app.infrastructure.security.contrasenas import HasherArgon2
from app.interfaces.api.dependencies import crear_servicio_analisis, obtener_proveedor_ia

DOMINIO = "demo.perfilrapido.test"
MARCADOR = f"laura.gomez@{DOMINIO}"

RECLUTADORES = [("Laura Gómez", "laura.gomez"), ("Andrés Pérez", "andres.perez")]


class SinCorreos:
    """Las cuentas de demostración no reciben correos."""

    def enviar_no_seleccionado(self, *_) -> None: ...

    def enviar_seleccionado(self, *_) -> None: ...


@dataclass(frozen=True)
class CandidatoDemo:
    nombre: str
    usuario: str
    perfil: DatosPerfil
    requiere_revision: bool = False


CANDIDATOS = [
    CandidatoDemo(
        "Valentina Ríos",
        "valentina.rios",
        DatosPerfil(
            formacion="Profesional en Estadística, Universidad Nacional de Colombia.",
            experiencia=(
                "3 años como analista de datos en el sector retail: tableros en Power BI, "
                "consultas SQL sobre ventas e inventario y modelos de pronóstico en Python."
            ),
            certificaciones="Microsoft Certified: Power BI Data Analyst Associate.",
            habilidades=["SQL", "Python", "Power BI", "Excel avanzado", "Estadística"],
        ),
    ),
    CandidatoDemo(
        "Santiago Morales",
        "santiago.morales",
        DatosPerfil(
            formacion="Ingeniero de Sistemas, Universidad de Antioquia.",
            experiencia=(
                "4 años desarrollando APIs REST con Python y FastAPI, bases de datos "
                "PostgreSQL, pruebas automatizadas y despliegues con Docker."
            ),
            certificaciones="AWS Certified Cloud Practitioner.",
            habilidades=["Python", "FastAPI", "PostgreSQL", "Docker", "Git", "SQL"],
        ),
    ),
    CandidatoDemo(
        "Camila Herrera",
        "camila.herrera",
        DatosPerfil(
            formacion="Diseñadora Gráfica, Universidad Jorge Tadeo Lozano.",
            experiencia=(
                "2 años en diseño de interfaces para aplicaciones móviles y web, "
                "investigación con usuarios y prototipos en Figma."
            ),
            certificaciones="Google UX Design Certificate.",
            habilidades=["Figma", "Investigación de usuarios", "Prototipado", "HTML", "CSS"],
        ),
    ),
    CandidatoDemo(
        "Juan Pablo Castro",
        "juanpablo.castro",
        DatosPerfil(
            formacion="Contador Público, Universidad del Valle.",
            experiencia=(
                "1 año como auxiliar contable: conciliaciones bancarias, causación de "
                "facturas y apoyo en declaraciones tributarias con Siigo."
            ),
            habilidades=["Contabilidad", "Excel avanzado", "Siigo", "NIIF"],
        ),
    ),
    CandidatoDemo(
        "Daniela Vargas",
        "daniela.vargas",
        DatosPerfil(
            formacion="Tecnóloga en Análisis y Desarrollo de Software, SENA.",
            experiencia=(
                "2 años como desarrolladora frontend con React y TypeScript; "
                "componentes accesibles y pruebas con Testing Library."
            ),
            habilidades=["React", "TypeScript", "JavaScript", "HTML", "CSS", "Git"],
        ),
    ),
    CandidatoDemo(
        "Mateo Jiménez",
        "mateo.jimenez",
        DatosPerfil(
            formacion="Técnico en Asistencia Administrativa, SENA.",
            experiencia=(
                "Atención al cliente durante 2 años, manejo de agenda, archivo y "
                "elaboración de informes en Excel."
            ),
            habilidades=["Excel avanzado", "Atención al cliente", "Gestión documental"],
        ),
        # Muestra la marca de revisión que se pone cuando la hoja de vida trae texto oculto.
        requiere_revision=True,
    ),
]


@dataclass(frozen=True)
class VacanteDemo:
    reclutador: int
    datos: DatosVacante
    estado: str  # borrador | publicada | cerrada


def _requisitos(*pares: tuple[str, str | None]) -> list[Requisito]:
    return [Requisito(habilidad, nivel) for habilidad, nivel in pares]


VACANTES = [
    VacanteDemo(
        0,
        DatosVacante(
            cargo="Analista de datos",
            salario="$3.500.000 a $4.200.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
            descripcion=(
                "Buscamos una persona que convierta datos de ventas en información útil "
                "para la toma de decisiones: tableros, indicadores y análisis ad hoc."
            ),
            formacion_requerida="Profesional en estadística, ingeniería o afines.",
            experiencia_requerida="2 años en análisis de datos.",
            requisitos=_requisitos(
                ("SQL", "Avanzado"), ("Power BI", "Intermedio"), ("Python", None)
            ),
        ),
        "publicada",
    ),
    VacanteDemo(
        0,
        DatosVacante(
            cargo="Desarrollador backend Python",
            salario="$6.000.000 a $7.500.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.REMOTO,
            descripcion=(
                "Desarrollo y mantenimiento de APIs REST para la plataforma de pagos, "
                "con buenas prácticas de pruebas y seguridad."
            ),
            formacion_requerida="Ingeniería de sistemas o tecnología en desarrollo de software.",
            experiencia_requerida="3 años desarrollando servicios web.",
            requisitos=_requisitos(
                ("Python", "Avanzado"),
                ("FastAPI", None),
                ("PostgreSQL", "Intermedio"),
                ("Docker", None),
            ),
        ),
        "publicada",
    ),
    VacanteDemo(
        0,
        DatosVacante(
            cargo="Diseñador UX/UI",
            salario="$4.000.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_FIJO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
            descripcion=(
                "Diseño de experiencias para nuestra aplicación móvil: investigación, "
                "flujos, prototipos y sistema de diseño."
            ),
            experiencia_requerida="1 año en diseño de producto digital.",
            requisitos=_requisitos(("Figma", "Avanzado"), ("Investigación de usuarios", None)),
        ),
        "publicada",
    ),
    VacanteDemo(
        0,
        DatosVacante(
            cargo="Practicante de soporte TI",
            salario="$1.400.000 mensuales",
            tipo_contrato=TipoContrato.APRENDIZAJE,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
            descripcion="Apoyo a la mesa de ayuda: atención de casos e inventario de equipos.",
            formacion_requerida="Estudiante de tecnología en sistemas o afines.",
            requisitos=_requisitos(("Atención al cliente", None)),
        ),
        "borrador",
    ),
    VacanteDemo(
        1,
        DatosVacante(
            cargo="Contador junior",
            salario="$2.800.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_FIJO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
            descripcion=(
                "Apoyo al área contable en conciliaciones, causaciones y preparación de "
                "información para impuestos."
            ),
            formacion_requerida="Contador público con tarjeta profesional.",
            experiencia_requerida="1 año en cargos contables.",
            requisitos=_requisitos(
                ("Contabilidad", "Intermedio"), ("NIIF", None), ("Excel avanzado", None)
            ),
        ),
        "publicada",
    ),
    VacanteDemo(
        1,
        DatosVacante(
            cargo="Desarrolladora frontend React",
            salario="$5.500.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
            descripcion=(
                "Construcción de interfaces web accesibles para el portal de clientes, "
                "en un equipo ágil."
            ),
            experiencia_requerida="2 años con React.",
            requisitos=_requisitos(
                ("React", "Avanzado"), ("TypeScript", "Intermedio"), ("CSS", None)
            ),
        ),
        "publicada",
    ),
    VacanteDemo(
        1,
        DatosVacante(
            cargo="Asistente administrativo",
            salario="$1.000.000 mensuales",
            tipo_contrato=TipoContrato.OBRA_O_LABOR,
            jornada=Jornada.MEDIO_TIEMPO,
            modalidad=Modalidad.PRESENCIAL,
            descripcion="Gestión de agenda, archivo y atención a proveedores.",
            requisitos=_requisitos(("Excel avanzado", None), ("Gestión documental", None)),
        ),
        "cerrada",
    ),
]

# (candidato, vacante, estado final de la postulación)
POSTULACIONES = [
    (0, 0, EstadoPostulacion.EN_REVISION),
    (1, 0, EstadoPostulacion.RECIBIDA),
    (5, 0, EstadoPostulacion.RECIBIDA),
    (1, 1, EstadoPostulacion.SELECCIONADA),
    (4, 1, EstadoPostulacion.EN_REVISION),
    (2, 2, EstadoPostulacion.EN_REVISION),
    (4, 2, EstadoPostulacion.NO_SELECCIONADA),
    (3, 4, EstadoPostulacion.SELECCIONADA),
    (5, 4, EstadoPostulacion.RECIBIDA),
    (4, 5, EstadoPostulacion.EN_REVISION),
    (0, 5, EstadoPostulacion.NO_SELECCIONADA),
]


def cargar_datos_demo(contrasena: str, analizar: bool = True) -> str:
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        usuarios = RepositorioUsuariosSQL(sesion)
        if usuarios.buscar_por_correo(MARCADOR) is not None:
            return "Los datos de demostración ya están cargados."

        hash_contrasena = HasherArgon2().hashear(contrasena)
        reloj = RelojSistema()
        candidatos = RepositorioCandidatosSQL(sesion)
        vacantes = ServicioVacantes(RepositorioVacantesSQL(sesion))
        postulaciones = ServicioPostulaciones(
            postulaciones=RepositorioPostulacionesSQL(sesion),
            candidatos=candidatos,
            vacantes=RepositorioVacantesSQL(sesion),
            auditor=AuditorSQL(sesion),
            reloj=reloj,
            notificador=SinCorreos(),
            enlace_postulaciones="",
        )
        fecha = reloj.ahora().date() + timedelta(days=2)
        encuentro = Encuentro("Calle de demostración 1", fecha, time(9), "6010000000")

        reclutadores = [
            usuarios.crear_interno(
                nombre, f"{usuario}@{DOMINIO}", hash_contrasena, NombreRol.RECLUTADOR
            ).id
            for nombre, usuario in RECLUTADORES
        ]

        ids_candidatos = []
        for c in CANDIDATOS:
            usuario = usuarios.crear_candidato(
                c.nombre, f"{c.usuario}@{DOMINIO}", hash_contrasena, VERSION_POLITICA_DATOS
            )
            usuarios.activar(usuario.id)
            ahora = datetime.now(UTC)
            candidatos.guardar_perfil(usuario.id, c.perfil, c.requiere_revision, ahora, ahora)
            ids_candidatos.append(usuario.id)
        usuarios.confirmar()

        ids_vacantes = []
        for v in VACANTES:
            reclutador = reclutadores[v.reclutador]
            vacante = vacantes.crear(reclutador, v.datos)
            if v.estado in ("publicada", "cerrada"):
                vacantes.publicar(reclutador, vacante.id)
            ids_vacantes.append(vacante.id)

        analisis = crear_servicio_analisis(sesion, obtener_proveedor_ia())
        completados = 0
        for indice_candidato, indice_vacante, estado in POSTULACIONES:
            postulacion = postulaciones.postularse(
                ids_candidatos[indice_candidato], ids_vacantes[indice_vacante]
            )
            reclutador = reclutadores[VACANTES[indice_vacante].reclutador]
            if estado != EstadoPostulacion.RECIBIDA:
                postulaciones.cambiar_estado(reclutador, postulacion.id, estado, encuentro)
            if analizar and analisis.analizar(postulacion.id).estado == "completado":
                completados += 1

        # Se cierra después de recibir postulaciones, para que también tenga historial.
        for v, vacante_id in zip(VACANTES, ids_vacantes, strict=True):
            if v.estado == "cerrada":
                vacantes.cerrar(reclutadores[v.reclutador], vacante_id)
    finally:
        sesiones.close()

    return (
        f"Datos de demostración cargados: {len(RECLUTADORES)} reclutadores, "
        f"{len(CANDIDATOS)} candidatos, {len(VACANTES)} vacantes, "
        f"{len(POSTULACIONES)} postulaciones ({completados} análisis completados)."
    )


def cargar_si_esta_configurado() -> str | None:
    """Usado por preparar_despliegue: no hace nada si la variable no está definida."""
    contrasena = os.environ.get("DATOS_DEMO_CONTRASENA", "")
    if not contrasena:
        return None
    if len(contrasena) < 8:
        return "DATOS_DEMO_CONTRASENA debe tener al menos 8 caracteres: no se cargan datos."
    return cargar_datos_demo(contrasena)


def main() -> None:
    cargar_archivo_env()
    print(cargar_si_esta_configurado() or "Sin DATOS_DEMO_CONTRASENA: no se cargan datos.")


if __name__ == "__main__":
    main()
