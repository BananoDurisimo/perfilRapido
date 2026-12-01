"""Pruebas de la configuración de la base de datos (T04)."""

import pytest

from app.infrastructure.database.config import (
    DatabaseUrlNoConfigurada,
    normalizar_url,
    obtener_database_url,
)


@pytest.mark.parametrize(
    "url",
    ["postgres://u:p@host:5432/db", "postgresql://u:p@host:5432/db"],
)
def test_normaliza_la_url_del_proveedor_a_psycopg(url):
    assert normalizar_url(url) == "postgresql+psycopg://u:p@host:5432/db"


def test_respeta_una_url_que_ya_indica_el_driver():
    url = "postgresql+psycopg://u:p@host/db"

    assert normalizar_url(url) == url


def test_falla_con_un_mensaje_claro_sin_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(DatabaseUrlNoConfigurada):
        obtener_database_url()
