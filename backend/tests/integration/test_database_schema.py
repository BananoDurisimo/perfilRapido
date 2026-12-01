"""Comprueba el esquema creado por ``alembic upgrade head`` (T04).

Necesita una base PostgreSQL migrada (``DATABASE_URL``). Si no está configurada, la prueba
se omite en local; en la integración continua siempre se ejecuta.
"""

import pytest
from sqlalchemy import create_engine, inspect, text

from app.infrastructure.config import ConfigurationError, get_database_url

EXPECTED_TABLES = {
    "roles",
    "users",
    "account_tokens",
    "candidates",
    "data_consents",
    "vacancies",
    "skills",
    "candidate_skills",
    "vacancy_requirements",
    "job_applications",
    "analyses",
    "audit_logs",
}


@pytest.fixture(scope="module")
def engine():
    try:
        url = get_database_url()
    except ConfigurationError:
        pytest.skip("DATABASE_URL no está configurada")
    engine = create_engine(url)
    yield engine
    engine.dispose()


def test_all_tables_exist(engine) -> None:
    tables = set(inspect(engine).get_table_names())

    assert EXPECTED_TABLES <= tables


def test_fixed_roles_are_loaded(engine) -> None:
    with engine.connect() as connection:
        roles = {row[0] for row in connection.execute(text("SELECT name FROM roles"))}

    assert roles == {"admin", "recruiter", "candidate"}


def test_job_application_is_unique_per_candidate_and_vacancy(engine) -> None:
    constraints = inspect(engine).get_unique_constraints("job_applications")

    assert any(
        set(constraint["column_names"]) == {"candidate_id", "vacancy_id"}
        for constraint in constraints
    )


def test_no_columns_for_protected_attributes(engine) -> None:
    """Constitución 5.1: el esquema no tiene dónde guardar atributos protegidos."""
    forbidden = {"address", "birth_date", "age", "gender", "nationality", "photo", "marital_status"}
    inspector = inspect(engine)

    for table in EXPECTED_TABLES:
        columns = {column["name"] for column in inspector.get_columns(table)}
        assert not columns & forbidden, f"{table} tiene columnas prohibidas"
