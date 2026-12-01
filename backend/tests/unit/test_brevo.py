"""Pruebas del cliente de Brevo con un transporte HTTP simulado (sin llamadas reales)."""

import json

import httpx
import pytest

from app.domain.users.errors import ErrorServicioCorreo
from app.infrastructure.email.brevo import URL_BREVO, EnviadorBrevo


def _enviador(manejador) -> EnviadorBrevo:
    cliente = httpx.Client(transport=httpx.MockTransport(manejador))
    return EnviadorBrevo("clave-de-prueba", "no-responder@ejemplo.test", cliente=cliente)


def test_envia_solo_nombre_y_correo_del_destinatario():
    peticiones = []

    def manejador(peticion):
        peticiones.append(peticion)
        return httpx.Response(201, json={"messageId": "x"})

    _enviador(manejador).enviar_verificacion(
        "Ana <Prueba>", "ana@ejemplo.test", "https://app.ejemplo.test/verificar-correo?token=abc"
    )

    peticion = peticiones[0]
    cuerpo = json.loads(peticion.content)
    assert str(peticion.url) == URL_BREVO
    assert peticion.headers["api-key"] == "clave-de-prueba"
    assert cuerpo["to"] == [{"email": "ana@ejemplo.test", "name": "Ana <Prueba>"}]
    assert "token=abc" in cuerpo["htmlContent"]
    # El nombre se escapa para que no pueda inyectar HTML en el correo.
    assert "Ana &lt;Prueba&gt;" in cuerpo["htmlContent"]


def test_un_error_de_brevo_se_traduce_a_error_de_servicio():
    enviador = _enviador(lambda peticion: httpx.Response(500))

    with pytest.raises(ErrorServicioCorreo):
        enviador.enviar_verificacion("Ana", "ana@ejemplo.test", "https://ejemplo.test")
