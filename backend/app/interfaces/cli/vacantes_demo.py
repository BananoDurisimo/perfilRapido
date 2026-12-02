"""Vacantes adicionales de demostración, una por cada perfil de prueba.

No crea usuarios: las asigna a los reclutadores de demostración que ya existan (ver
datos_demo.py). Si no existen, no hace nada. Es idempotente: no repite una vacante si el
reclutador ya tiene una con ese cargo, en cualquier estado.

Lo usa preparar_despliegue en cada arranque; también se puede ejecutar a mano:

    python -m app.interfaces.cli.vacantes_demo
"""

from app.application.vacancies.gestion import ServicioVacantes
from app.domain.vacancies.entities import (
    DatosVacante,
    Jornada,
    Modalidad,
    Requisito,
    TipoContrato,
)
from app.entorno import cargar_archivo_env
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.repositorio_vacantes import RepositorioVacantesSQL
from app.infrastructure.database.session import obtener_sesion
from app.interfaces.cli.datos_demo import DOMINIO, RECLUTADORES


def _requisitos(*habilidades: str) -> list[Requisito]:
    return [Requisito(h) for h in habilidades]


# (reclutador de demostración, datos de la vacante)
VACANTES = [
    (
        0,
        DatosVacante(
            cargo="Enfermero(a) profesional de urgencias",
            descripcion=(
                "Atención de pacientes en urgencias: clasificación en triage, administración de "
                "medicamentos, registro clínico y coordinación del equipo auxiliar de cada turno."
            ),
            formacion_requerida="Profesional en enfermería con registro vigente.",
            experiencia_requerida="2 años en urgencias u hospitalización.",
            requisitos=_requisitos(
                "Triage",
                "Administración de medicamentos",
                "Historia clínica electrónica",
                "Seguridad del paciente",
            ),
            salario="$3.800.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
        ),
    ),
    (
        0,
        DatosVacante(
            cargo="Ingeniero(a) civil residente de obra",
            descripcion=(
                "Dirección en campo de un proyecto de vivienda: programación, presupuesto, control "
                "de calidad y supervisión de contratistas."
            ),
            formacion_requerida="Ingeniería civil con matrícula profesional.",
            experiencia_requerida="3 años como residente de obra.",
            requisitos=_requisitos(
                "AutoCAD", "Presupuestos de obra", "Programación de obra", "Norma NSR-10"
            ),
            salario="$5.200.000 mensuales",
            tipo_contrato=TipoContrato.OBRA_O_LABOR,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
        ),
    ),
    (
        0,
        DatosVacante(
            cargo="Chef de cocina",
            descripcion=(
                "Liderazgo de la cocina de un restaurante: diseño de menús, estandarización de "
                "recetas, control de costos y formación de la brigada."
            ),
            formacion_requerida="Técnico o tecnólogo en gastronomía.",
            experiencia_requerida="4 años en cocina, con personal a cargo.",
            requisitos=_requisitos(
                "Diseño de menús",
                "Control de costos",
                "Manipulación de alimentos",
                "Manejo de inventarios",
            ),
            salario="$3.500.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_FIJO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
        ),
    ),
    (
        0,
        DatosVacante(
            cargo="Coordinador(a) logístico",
            descripcion=(
                "Planeación de rutas, gestión de inventarios del centro de distribución y "
                "seguimiento de indicadores de entrega."
            ),
            formacion_requerida="Ingeniería industrial, logística o afines.",
            experiencia_requerida="2 años en logística o cadena de suministro.",
            requisitos=_requisitos(
                "SAP", "Gestión de inventarios", "Planeación de rutas", "Excel avanzado"
            ),
            salario="$4.300.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
        ),
    ),
    (
        1,
        DatosVacante(
            cargo="Abogado(a) laboralista",
            descripcion=(
                "Asesoría a empresas en derecho laboral: contratos, conceptos jurídicos y "
                "representación en audiencias y conciliaciones."
            ),
            formacion_requerida="Derecho, con especialización en derecho laboral.",
            experiencia_requerida="3 años en derecho laboral.",
            requisitos=_requisitos(
                "Derecho laboral", "Seguridad social", "Redacción de contratos", "Litigio laboral"
            ),
            salario="$5.000.000 a $6.000.000 mensuales",
            tipo_contrato=TipoContrato.PRESTACION_DE_SERVICIOS,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.HIBRIDO,
        ),
    ),
    (
        1,
        DatosVacante(
            cargo="Especialista en marketing digital",
            descripcion=(
                "Planeación y optimización de campañas digitales, posicionamiento en buscadores y "
                "análisis de resultados para marcas de consumo."
            ),
            formacion_requerida="Comunicación, publicidad, mercadeo o afines.",
            experiencia_requerida="2 años en marketing digital.",
            requisitos=_requisitos("Google Ads", "Meta Ads", "SEO", "Google Analytics"),
            salario="$3.900.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.REMOTO,
        ),
    ),
    (
        1,
        DatosVacante(
            cargo="Docente de inglés",
            descripcion=(
                "Clases de inglés para bachillerato con enfoque comunicativo, planeación "
                "curricular y seguimiento del avance de los estudiantes."
            ),
            formacion_requerida="Licenciatura en lenguas o en inglés.",
            experiencia_requerida="2 años en docencia.",
            requisitos=_requisitos(
                "Enseñanza de inglés", "Inglés C1", "Planeación curricular", "Google Classroom"
            ),
            salario="$45.000 por hora",
            tipo_contrato=TipoContrato.TERMINO_FIJO,
            jornada=Jornada.POR_HORAS,
            modalidad=Modalidad.PRESENCIAL,
        ),
    ),
    (
        1,
        DatosVacante(
            cargo="Técnico(a) electromecánico",
            descripcion=(
                "Mantenimiento preventivo y correctivo de los equipos de una planta de producción, "
                "con registro de órdenes de trabajo."
            ),
            formacion_requerida="Técnico o tecnólogo en electromecánica o afines.",
            experiencia_requerida="2 años en mantenimiento industrial.",
            requisitos=_requisitos(
                "Mantenimiento preventivo",
                "Mantenimiento correctivo",
                "Norma RETIE",
                "Tableros eléctricos",
            ),
            salario="$2.600.000 mensuales",
            tipo_contrato=TipoContrato.TERMINO_INDEFINIDO,
            jornada=Jornada.TIEMPO_COMPLETO,
            modalidad=Modalidad.PRESENCIAL,
        ),
    ),
]


def cargar_vacantes_demo() -> str | None:
    """Crea y publica las vacantes que falten. Devuelve None si no hay nada que hacer."""
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        usuarios = RepositorioUsuariosSQL(sesion)
        vacantes = ServicioVacantes(RepositorioVacantesSQL(sesion))
        reclutadores = [
            usuarios.buscar_por_correo(f"{usuario}@{DOMINIO}") for _, usuario in RECLUTADORES
        ]
        creadas = 0
        for indice, datos in VACANTES:
            reclutador = reclutadores[indice]
            if reclutador is None:
                continue
            existentes = {v.cargo for v in vacantes.listar_del_reclutador(reclutador.id)}
            if datos.cargo in existentes:
                continue
            vacante = vacantes.crear(reclutador.id, datos)
            vacantes.publicar(reclutador.id, vacante.id)
            creadas += 1
    finally:
        sesiones.close()
    return f"Vacantes adicionales de demostración creadas: {creadas}." if creadas else None


def main() -> None:
    cargar_archivo_env()
    print(cargar_vacantes_demo() or "Sin vacantes adicionales por crear.")


if __name__ == "__main__":
    main()
