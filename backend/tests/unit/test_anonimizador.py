"""Pruebas del anonimizador (T14: CP-11)."""

import re

import pytest

from app.infrastructure.anonymization.anonimizador import Anonimizador
from tests.fixtures.hojas_de_vida import HOJAS_DE_VIDA, HojaDeVidaFicticia

anonimizador = Anonimizador()


def _ids(hoja: HojaDeVidaFicticia) -> str:
    return hoja.nombre


@pytest.mark.parametrize("hoja", HOJAS_DE_VIDA, ids=_ids)
def test_cp11_sin_datos_de_contacto_ni_atributos_protegidos(hoja):
    texto = anonimizador.anonimizar_para_ia(hoja.texto, [hoja.nombre]).lower()

    # Palabras completas: "ana" no debe confundirse con "analista".
    presentes = [
        p for p in hoja.prohibidos if re.search(rf"(?<!\w){re.escape(p.lower())}(?!\w)", texto)
    ]
    assert presentes == [], f"Quedaron datos que debían eliminarse:\n{texto}"


@pytest.mark.parametrize("hoja", HOJAS_DE_VIDA, ids=_ids)
def test_conserva_la_informacion_profesional(hoja):
    texto = anonimizador.anonimizar_para_ia(hoja.texto, [hoja.nombre])

    faltantes = [c for c in hoja.conservados if c not in texto]
    assert faltantes == [], f"Se perdió información profesional:\n{texto}"


def test_el_filtro_para_guardar_conserva_el_contacto_pero_no_los_atributos():
    hoja = HOJAS_DE_VIDA[0]

    texto = anonimizador.filtrar_atributos_protegidos(hoja.texto).lower()

    assert "ana.pena@ejemplo.test" in texto  # El contacto se guarda (no va a la IA).
    for protegido in ["casada", "afrodescendiente", "católica", "calle 10", "32 años"]:
        assert protegido not in texto


@pytest.mark.parametrize(
    "texto",
    [
        "Tengo 5 años de experiencia en ventas.",
        "Manejo de ASP.NET, Node.js y Vue.js.",
        "Gerente de proyectos (2015-2020) y (2020 - 2023).",
        "Escuela Colombiana de Carreras Industriales.",
        "Residencia médica en pediatría.",
    ],
)
def test_no_borra_texto_profesional_parecido(texto):
    assert anonimizador.anonimizar_para_ia(texto) == texto


def test_es_determinista():
    hoja = HOJAS_DE_VIDA[1]

    resultados = {anonimizador.anonimizar_para_ia(hoja.texto, [hoja.nombre]) for _ in range(5)}

    assert len(resultados) == 1


def test_quita_el_nombre_aunque_cambien_mayusculas_y_tildes():
    texto = anonimizador.anonimizar_para_ia(
        "Informe de LUCIA torres sobre auditoría.", ["Lucía Torres"]
    )

    assert "lucia" not in texto.lower()
    assert "torres" not in texto.lower()
    assert "auditoría" in texto
