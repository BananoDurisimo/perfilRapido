"""Borra los candidatos con más de 12 meses de inactividad (T18: RF-16) y los tokens
vencidos (enlaces de verificación y recuperación y sesiones), que si no crecerían sin fin.

Lo ejecuta a diario el flujo programado `.github/workflows/borrado-inactividad.yml`
(decisión de T01), con DATABASE_URL tomada de los secretos del repositorio:

    python -m app.interfaces.cli.borrar_inactivos
"""

from app.application.audit.borrado_inactividad import ServicioBorradoInactividad
from app.infrastructure.database.repositorio_auditoria import AuditorSQL, RepositorioAuditoriaSQL
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.reloj import RelojSistema


def main() -> int:
    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        servicio = ServicioBorradoInactividad(
            RepositorioAuditoriaSQL(sesion), AuditorSQL(sesion), RelojSistema()
        )
        borrados = servicio.ejecutar()
        usuarios = RepositorioUsuariosSQL(sesion)
        tokens = usuarios.borrar_tokens_vencidos(RelojSistema().ahora())
        usuarios.confirmar()
    finally:
        sesiones.close()
    print(f"Candidatos eliminados por inactividad: {borrados}.")
    print(f"Tokens vencidos eliminados: {tokens}.")
    return borrados


if __name__ == "__main__":
    main()
