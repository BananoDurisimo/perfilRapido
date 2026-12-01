"""Pruebas del formato único de errores (T05).

Usan solo datos ficticios. Verifican que ninguna respuesta ni log exponga trazas
internas o datos personales.
"""

import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.interfaces.api.errors import (
    INTERNAL_ERROR_MESSAGE,
    TRACE_ID_HEADER,
    VALIDATION_ERROR_MESSAGE,
    AppError,
)
from app.main import create_app

FAKE_EMAIL = "ana.prueba@example.com"


class _FakePayload(BaseModel):
    age_in_years: int


@pytest.fixture
def client() -> TestClient:
    app = create_app()

    @app.get("/_test/controlled")
    def controlled() -> None:
        raise AppError("VACANCY_NOT_PUBLISHED", "La vacante no está publicada.", 409)

    @app.get("/_test/unexpected")
    def unexpected() -> None:
        raise RuntimeError(f"fallo con el correo {FAKE_EMAIL}")

    @app.post("/_test/validation")
    def validation(payload: _FakePayload) -> None:
        return None

    return TestClient(app, raise_server_exceptions=False)


def _assert_error_format(response, status: int, code: str) -> dict:
    assert response.status_code == status
    error = response.json()["error"]
    assert error["code"] == code
    assert error["message"]
    assert error["trace_id"]
    assert response.headers[TRACE_ID_HEADER] == error["trace_id"]
    return error


def test_controlled_error_uses_single_format(client: TestClient) -> None:
    response = client.get("/_test/controlled")

    error = _assert_error_format(response, 409, "VACANCY_NOT_PUBLISHED")
    assert error["message"] == "La vacante no está publicada."


def test_unexpected_error_hides_internal_details(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/_test/unexpected")

    error = _assert_error_format(response, 500, "INTERNAL_ERROR")
    assert error["message"] == INTERNAL_ERROR_MESSAGE
    assert FAKE_EMAIL not in response.text
    assert "Traceback" not in response.text
    assert "RuntimeError" not in response.text
    # El log identifica el error, pero no guarda el dato personal del mensaje.
    assert error["trace_id"] in caplog.text
    assert "RuntimeError" in caplog.text
    assert FAKE_EMAIL not in caplog.text


def test_validation_error_does_not_echo_input(client: TestClient) -> None:
    response = client.post("/_test/validation", json={"age_in_years": FAKE_EMAIL})

    error = _assert_error_format(response, 422, "VALIDATION_ERROR")
    assert error["message"] == VALIDATION_ERROR_MESSAGE
    assert error["details"] == [{"field": "age_in_years", "type": "int_parsing"}]
    assert FAKE_EMAIL not in response.text


def test_unknown_route_uses_single_format(client: TestClient) -> None:
    response = client.get("/ruta-que-no-existe")

    error = _assert_error_format(response, 404, "NOT_FOUND")
    assert error["message"] == "El recurso solicitado no existe."
