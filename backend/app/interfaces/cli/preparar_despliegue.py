"""Prepara la base de datos al arrancar la API en un despliegue (T29).

1. Aplica las migraciones pendientes (`alembic upgrade head`).
2. Si están definidas ADMIN_CORREO y ADMIN_CONTRASENA, deja ese administrador listo para
   ingresar: lo crea si no existe (ADMIN_NOMBRE es opcional) y, si ya existe, le asigna
   ADMIN_CONTRASENA cuando no coincide y lo reactiva si estaba desactivado. Así, cambiar
   la variable en Render y volver a desplegar recupera el acceso. Una cuenta con ese
   correo que no sea de administrador no se modifica.
3. Si está definida DATOS_DEMO_CONTRASENA, carga una sola vez los datos de demostración
   (ver datos_demo.py).
4. Si existen los reclutadores de demostración, crea las vacantes adicionales que les falten
   (ver vacantes_demo.py). No crea usuarios.
5. Guarda la traducción fija de las vacantes de demostración (ver traducciones_demo.py).

Nada de esto llama a la IA, para que la API arranque rápido. Las traducciones pendientes y
los análisis que quedaron sin terminar los hace `reintentar_analisis`, que Render ejecuta
en segundo plano mientras la API ya atiende.

Pensado para el comando de inicio en Render, cuyo plan gratuito no ofrece consola:

    python -m app.interfaces.cli.preparar_despliegue && uvicorn app.main:app ...
"""

import os
from pathlib import Path

from alembic import command
from alembic.config import Config

from app.domain.users.entities import EstadoUsuario, NombreRol, normalizar_correo
from app.domain.users.errors import CorreoYaRegistrado
from app.entorno import cargar_archivo_env
from app.infrastructure.database.repositorio_usuarios import RepositorioUsuariosSQL
from app.infrastructure.database.session import obtener_sesion
from app.infrastructure.security.contrasenas import HasherArgon2
from app.interfaces.cli.datos_demo import cargar_si_esta_configurado
from app.interfaces.cli.traducciones_demo import traducir_vacantes_demo
from app.interfaces.cli.vacantes_demo import cargar_vacantes_demo

PYPROJECT = Path(__file__).resolve().parents[3] / "pyproject.toml"


def aplicar_migraciones() -> None:
    command.upgrade(Config(toml_file=str(PYPROJECT)), "head")


def crear_administrador_inicial() -> str:
    correo = normalizar_correo(os.environ.get("ADMIN_CORREO", ""))
    contrasena = os.environ.get("ADMIN_CONTRASENA", "")
    if not correo or not contrasena:
        return "Sin ADMIN_CORREO y ADMIN_CONTRASENA: no se crea administrador."
    if contrasena != contrasena.strip():
        print("Aviso: ADMIN_CONTRASENA empieza o termina con espacios; se usan tal cual.")
    if len(contrasena) < 8:
        return "ADMIN_CONTRASENA debe tener al menos 8 caracteres: no se crea administrador."

    sesiones = obtener_sesion()
    sesion = next(sesiones)
    try:
        repo = RepositorioUsuariosSQL(sesion)
        existente = repo.buscar_por_correo(correo)
        if existente is not None:
            return _sincronizar_administrador(repo, existente, contrasena)
        nombre = os.environ.get("ADMIN_NOMBRE", "").strip() or "Administrador"
        repo.crear_interno(
            nombre, correo, HasherArgon2().hashear(contrasena), NombreRol.ADMINISTRADOR
        )
        repo.confirmar()
    except CorreoYaRegistrado:
        return "El administrador inicial ya existe."
    finally:
        sesiones.close()
    return "Administrador inicial creado."


def _sincronizar_administrador(repo: RepositorioUsuariosSQL, usuario, contrasena: str) -> str:
    if usuario.rol != NombreRol.ADMINISTRADOR:
        return "ADMIN_CORREO pertenece a una cuenta que no es de administrador: no se modifica."
    cambios = []
    hasher = HasherArgon2()
    if not hasher.verificar(repo.obtener_hash_contrasena(usuario.id), contrasena):
        repo.actualizar_contrasena(usuario.id, hasher.hashear(contrasena))
        cambios.append("contraseña actualizada desde ADMIN_CONTRASENA")
    if usuario.estado != EstadoUsuario.ACTIVO:
        repo.cambiar_estado(usuario.id, EstadoUsuario.ACTIVO)
        cambios.append("cuenta reactivada")
    if not cambios:
        return "El administrador inicial ya existe."
    repo.confirmar()
    return "Administrador inicial: " + " y ".join(cambios) + "."


def main() -> None:
    cargar_archivo_env()
    aplicar_migraciones()
    print(crear_administrador_inicial())
    mensaje_demo = cargar_si_esta_configurado()
    if mensaje_demo:
        print(mensaje_demo)
    for paso in (cargar_vacantes_demo, traducir_vacantes_demo):
        mensaje = paso()
        if mensaje:
            print(mensaje)


if __name__ == "__main__":
    main()
