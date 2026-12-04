"""Textos en inglés de las vacantes de demostración y traducción de las pendientes.

Las vacantes de demostración traen su traducción aquí: así el cambio de idioma funciona
aunque no haya proveedor de IA. Solo se aplica si la vacante conserva los textos originales.

Las demás vacantes publicadas sin traducir (creadas antes de existir esta función o cuando
la IA no estaba disponible) se traducen con el proveedor configurado, con un límite de
tiempo para no retrasar el arranque de la API.

Las de demostración las guarda preparar_despliegue en cada arranque y las pendientes las
traduce reintentar_analisis en segundo plano. También se puede ejecutar a mano:

    python -m app.interfaces.cli.traducciones_demo
"""

from app.application.vacancies.traduccion import ServicioTraduccionVacantes
from app.domain.vacancies.entities import (
    DatosVacante,
    Requisito,
    TextosVacante,
    Vacante,
    normalizar_requisitos,
)
from app.entorno import cargar_archivo_env
from app.infrastructure.ai.claude import ClienteClaude
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.repositorio_vacantes import RepositorioVacantesSQL
from app.infrastructure.database.session import obtener_sesion
from app.interfaces.api.dependencies import obtener_configuracion
from app.interfaces.cli import datos_demo, vacantes_demo

MAXIMO_POR_ARRANQUE = 15
SEGUNDOS_POR_ARRANQUE = 45

# cargo: (cargo, descripción, formación, experiencia, salario) en inglés.
_INGLES: dict[str, tuple[str, str, str | None, str | None, str | None]] = {
    "Analista de datos": (
        "Data Analyst",
        "We are looking for someone who can turn sales data into useful information for "
        "decision-making: dashboards, indicators and ad hoc analysis.",
        "Degree in statistics, engineering or a related field.",
        "2 years in data analysis.",
        "COP $3,500,000 to $4,200,000 per month",
    ),
    "Desarrollador backend Python": (
        "Python Backend Developer",
        "Development and maintenance of REST APIs for the payments platform, following good "
        "testing and security practices.",
        "Degree in systems engineering or software development.",
        "3 years developing web services.",
        "COP $6,000,000 to $7,500,000 per month",
    ),
    "Diseñador UX/UI": (
        "UX/UI Designer",
        "Experience design for our mobile app: research, flows, prototypes and design system.",
        None,
        "1 year in digital product design.",
        "COP $4,000,000 per month",
    ),
    "Practicante de soporte TI": (
        "IT Support Intern",
        "Help desk support: ticket handling and equipment inventory.",
        "Student of systems technology or a related field.",
        None,
        "COP $1,400,000 per month",
    ),
    "Contador junior": (
        "Junior Accountant",
        "Support for the accounting team with reconciliations, accruals and preparation of tax "
        "information.",
        "Certified public accountant with a professional license.",
        "1 year in accounting positions.",
        "COP $2,800,000 per month",
    ),
    "Desarrolladora frontend React": (
        "React Frontend Developer",
        "Building accessible web interfaces for the customer portal as part of an agile team.",
        None,
        "2 years with React.",
        "COP $5,500,000 per month",
    ),
    "Asistente administrativo": (
        "Administrative Assistant",
        "Calendar management, filing and supplier support.",
        None,
        None,
        "COP $1,000,000 per month",
    ),
    "Enfermero(a) profesional de urgencias": (
        "Emergency Room Registered Nurse",
        "Emergency patient care: triage classification, medication administration, clinical "
        "records and coordination of the assistant team on each shift.",
        "Degree in nursing with a valid license.",
        "2 years in emergency or inpatient care.",
        "COP $3,800,000 per month",
    ),
    "Ingeniero(a) civil residente de obra": (
        "Civil Engineer, Site Resident",
        "On-site management of a housing project: scheduling, budgeting, quality control and "
        "contractor supervision.",
        "Degree in civil engineering with a professional license.",
        "3 years as a site resident engineer.",
        "COP $5,200,000 per month",
    ),
    "Chef de cocina": (
        "Head Chef",
        "Leading a restaurant kitchen: menu design, recipe standardization, cost control and "
        "training of the kitchen brigade.",
        "Technical or technological degree in gastronomy.",
        "4 years in kitchens, leading a team.",
        "COP $3,500,000 per month",
    ),
    "Coordinador(a) logístico": (
        "Logistics Coordinator",
        "Route planning, distribution center inventory management and monitoring of delivery "
        "indicators.",
        "Degree in industrial engineering, logistics or a related field.",
        "2 years in logistics or supply chain.",
        "COP $4,300,000 per month",
    ),
    "Abogado(a) laboralista": (
        "Employment Lawyer",
        "Advising companies on labor law: contracts, legal opinions and representation in "
        "hearings and settlements.",
        "Law degree with a specialization in labor law.",
        "3 years in labor law.",
        "COP $5,000,000 to $6,000,000 per month",
    ),
    "Especialista en marketing digital": (
        "Digital Marketing Specialist",
        "Planning and optimization of digital campaigns, search engine optimization and results "
        "analysis for consumer brands.",
        "Degree in communications, advertising, marketing or a related field.",
        "2 years in digital marketing.",
        "COP $3,900,000 per month",
    ),
    "Docente de inglés": (
        "English Teacher",
        "English lessons for high school with a communicative approach, curriculum planning and "
        "monitoring of student progress.",
        "Bachelor's degree in languages or English teaching.",
        "2 years of teaching experience.",
        "COP $45,000 per hour",
    ),
    "Técnico(a) electromecánico": (
        "Electromechanical Technician",
        "Preventive and corrective maintenance of production plant equipment, including work "
        "order records.",
        "Technical or technological degree in electromechanics or a related field.",
        "2 years in industrial maintenance.",
        "COP $2,600,000 per month",
    ),
}

# Las habilidades que no están aquí se escriben igual en los dos idiomas (SQL, Figma, SAP…).
_HABILIDADES = {
    "administración de medicamentos": "medication administration",
    "atención al cliente": "customer service",
    "contabilidad": "accounting",
    "control de costos": "cost control",
    "derecho laboral": "labor law",
    "diseño de menús": "menu design",
    "enseñanza de inglés": "English teaching",
    "excel avanzado": "advanced Excel",
    "gestión de inventarios": "inventory management",
    "gestión documental": "document management",
    "historia clínica electrónica": "electronic health records",
    "inglés c1": "English C1",
    "investigación de usuarios": "user research",
    "litigio laboral": "labor litigation",
    "manejo de inventarios": "inventory handling",
    "manipulación de alimentos": "food handling",
    "mantenimiento correctivo": "corrective maintenance",
    "mantenimiento preventivo": "preventive maintenance",
    "niif": "IFRS",
    "norma nsr-10": "NSR-10 standard",
    "norma retie": "RETIE standard",
    "planeación curricular": "curriculum planning",
    "planeación de rutas": "route planning",
    "presupuestos de obra": "construction budgeting",
    "programación de obra": "construction scheduling",
    "redacción de contratos": "contract drafting",
    "seguridad del paciente": "patient safety",
    "seguridad social": "social security",
    "tableros eléctricos": "electrical panels",
}
_NIVELES = {"Avanzado": "Advanced", "Intermedio": "Intermediate"}


def _datos_demo() -> list[DatosVacante]:
    return [v.datos for v in datos_demo.VACANTES] + [datos for _, datos in vacantes_demo.VACANTES]


def traduccion_demo(vacante: Vacante) -> dict[str, TextosVacante] | None:
    """Los textos en los dos idiomas, si la vacante es de demostración y no se ha editado."""
    datos = next((d for d in _datos_demo() if d.cargo == vacante.cargo), None)
    if datos is None or datos.cargo not in _INGLES:
        return None
    originales = TextosVacante(
        cargo=datos.cargo,
        descripcion=datos.descripcion,
        formacion_requerida=datos.formacion_requerida,
        experiencia_requerida=datos.experiencia_requerida,
        salario=datos.salario,
        requisitos=normalizar_requisitos(datos.requisitos),
    )
    if vacante.textos != originales:
        return None
    cargo, descripcion, formacion, experiencia, salario = _INGLES[datos.cargo]
    return {
        "es": originales,
        "en": TextosVacante(
            cargo=cargo,
            descripcion=descripcion,
            formacion_requerida=formacion,
            experiencia_requerida=experiencia,
            salario=salario,
            requisitos=[
                Requisito(
                    _HABILIDADES.get(r.habilidad, r.habilidad),
                    _NIVELES.get(r.nivel, r.nivel) if r.nivel else None,
                )
                for r in originales.requisitos
            ],
        ),
    }


def traducir_vacantes_demo() -> str | None:
    """Guarda la traducción de las vacantes de demostración que no la tengan."""
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        usuarios = RepositorioUsuariosSQL(sesion)
        vacantes = RepositorioVacantesSQL(sesion)
        traducidas = 0
        for _, usuario in datos_demo.RECLUTADORES:
            reclutador = usuarios.buscar_por_correo(f"{usuario}@{datos_demo.DOMINIO}")
            if reclutador is None:
                continue
            for vacante in vacantes.listar_de_reclutador(reclutador.id):
                if vacante.traducciones is not None:
                    continue
                traducciones = traduccion_demo(vacante)
                if traducciones is not None:
                    vacantes.guardar_traducciones(vacante.id, traducciones)
                    traducidas += 1
        vacantes.confirmar()
    finally:
        sesiones.close()
    return f"Vacantes de demostración traducidas: {traducidas}." if traducidas else None


def traducir_vacantes_pendientes() -> str | None:
    """Traduce con la IA las publicadas que falten. Un fallo no detiene el despliegue."""
    config = obtener_configuracion()
    if config.proveedor_ia == "simulado" or not config.anthropic_api_key:
        return None
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        proveedor = ClienteClaude(
            config.anthropic_api_key, config.modelo_claude, timeout_segundos=20
        )
        traducidas = ServicioTraduccionVacantes(
            RepositorioVacantesSQL(sesion), proveedor
        ).traducir_pendientes(MAXIMO_POR_ARRANQUE, SEGUNDOS_POR_ARRANQUE)
    except Exception as exc:
        return f"No se pudieron traducir las vacantes pendientes ({type(exc).__name__})."
    finally:
        sesiones.close()
    return f"Vacantes traducidas con IA: {traducidas}." if traducidas else None


def main() -> None:
    cargar_archivo_env()
    print(traducir_vacantes_demo() or "Sin vacantes de demostración por traducir.")
    print(traducir_vacantes_pendientes() or "Sin otras vacantes traducidas.")


if __name__ == "__main__":
    main()
