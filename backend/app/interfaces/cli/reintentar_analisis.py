"""Retoma el trabajo de IA pendiente (T17).

1. Traduce al inglés las vacantes publicadas que no tengan traducción.
2. Reintenta los análisis pendientes, con error o que quedaron "en procesamiento" porque
   el servidor se reinició a mitad (BackgroundTasks pierde las tareas, PLAN.md sección 13).

Render lo ejecuta en segundo plano en cada arranque (render.yaml); también se puede
ejecutar a mano. Usa DATABASE_URL y ANTHROPIC_API_KEY.

    python -m app.interfaces.cli.reintentar_analisis
"""

from app.entorno import cargar_archivo_env
from app.infrastructure.database.session import obtener_sesion
from app.interfaces.api.dependencies import crear_servicio_analisis, obtener_proveedor_ia
from app.interfaces.cli.traducciones_demo import traducir_vacantes_pendientes


def main() -> None:
    cargar_archivo_env()
    print(traducir_vacantes_pendientes() or "Sin vacantes por traducir.")
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        servicio = crear_servicio_analisis(sesion, obtener_proveedor_ia())
        pendientes = servicio.pendientes_o_con_error()
        completados = 0
        for postulacion_id in pendientes:
            if servicio.analizar(postulacion_id).estado == "completado":
                completados += 1
    finally:
        sesiones.close()
    print(f"Análisis reintentados: {len(pendientes)}; completados: {completados}.")


if __name__ == "__main__":
    main()
