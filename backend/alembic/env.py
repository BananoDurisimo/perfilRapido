"""Entorno de Alembic para PerfilRápido (T04).

La URL de la base se toma de DATABASE_URL; los modelos se registran al importar
app.infrastructure.database.models.
"""

import logging

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.infrastructure.database import models  # noqa: F401  (registra las tablas)
from app.infrastructure.database.base import Base
from app.infrastructure.database.config import obtener_database_url

config = context.config
config.set_main_option("sqlalchemy.url", obtener_database_url())

# Sin alembic.ini: la configuración vive en pyproject.toml y los logs se configuran aquí.
logging.basicConfig(level=logging.WARNING, format="%(levelname)s [%(name)s] %(message)s")
logging.getLogger("alembic").setLevel(logging.INFO)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Genera el SQL sin conectarse a la base (`alembic upgrade head --sql`)."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
