"""Prueba de ejemplo (T03): comprueba que la API arranca y publica su documentación."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_documentacion_openapi_disponible():
    respuesta = client.get("/openapi.json")

    assert respuesta.status_code == 200
    assert respuesta.json()["info"]["title"] == "PerfilRápido API"


def test_chequeo_de_salud():
    respuesta = client.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}
