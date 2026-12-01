"""Reintenta todos los análisis pendientes o con error (T17).

BackgroundTasks pierde las tareas si el servidor se reinicia (PLAN.md sección 13): con
este comando se vuelven a ejecutar. Usa DATABASE_URL y ANTHROPIC_API_KEY.

    python -m app.interfaces.cli.reintentar_analisis
"""

from app.infrastructure.database.session import obtener_sesion
from app.interfaces.api.dependencies import crear_servicio_analisis, obtener_proveedor_ia


def main() -> None:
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
