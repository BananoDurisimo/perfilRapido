"""Prueba de humo: la aplicación arranca y publica su documentación OpenAPI."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_openapi_is_available() -> None:
    client = TestClient(create_app())

    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "PerfilRápido API"
