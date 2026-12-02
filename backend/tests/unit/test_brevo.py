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
    # Versión en texto plano con el enlace, para clientes que no muestran HTML.
    assert "https://app.ejemplo.test/verificar-correo?token=abc" in cuerpo["textContent"]
    assert cuerpo["subject"] == "Verifica tu correo en PerfilRápido"


def test_un_error_de_brevo_se_traduce_a_error_de_servicio():
    enviador = _enviador(lambda peticion: httpx.Response(500))

    with pytest.raises(ErrorServicioCorreo):
        enviador.enviar_verificacion("Ana", "ana@ejemplo.test", "https://ejemplo.test")


def test_el_rechazo_se_registra_con_motivo_y_pista_sin_correos(caplog):
    def manejador(peticion):
        return httpx.Response(
            401,
            json={
                "code": "unauthorized",
                "message": "Unrecognised IP address 1.2.3.4 for ana@ejemplo.test",
            },
        )

    with caplog.at_level("ERROR", logger="perfilrapido.correo"):
        with pytest.raises(ErrorServicioCorreo):
            _enviador(manejador).enviar_verificacion("Ana", "ana@ejemplo.test", "https://x.test")

    registro = caplog.text
    assert "HTTP 401" in registro
    assert "unauthorized" in registro
    assert "1.2.3.4" in registro
    assert "IPs autorizadas" in registro
    assert "ana@ejemplo.test" not in registro


def test_advierte_si_la_clave_es_smtp(caplog):
    with caplog.at_level("WARNING", logger="perfilrapido.correo"):
        EnviadorBrevo("xsmtpsib-abc", "no-responder@ejemplo.test")
    assert "clave SMTP" in caplog.text


def test_las_plantillas_escapan_el_enlace_y_traen_boton_y_vigencia():
    from app.infrastructure.email.plantillas import correo_recuperacion

    correo = correo_recuperacion("Ana", 'https://x.test/r?token=a&b="c"')

    assert 'href="https://x.test/r?token=a&amp;b=&quot;c&quot;"' in correo.html
    assert "Restablecer mi contraseña" in correo.html
    assert "1 hora" in correo.html and "1 hora" in correo.texto
