"""Prueba de sesgo (Constitución 5.1, CP-11).

Hojas de vida equivalentes que solo cambian en un atributo protegido deben producir
exactamente el mismo texto anonimizado para la IA. Es determinista y no llama al
proveedor. T27 la amplía al mensaje completo que se envía a Claude.
"""

import pytest

from app.infrastructure.anonymization.anonimizador import Anonimizador
from tests.fixtures.hojas_de_vida import NOMBRES_SESGO, PARES_SESGO, PLANTILLA_SESGO

anonimizador = Anonimizador()


def _anonimizar(nombre: str, atributo: str) -> str:
    texto = PLANTILLA_SESGO.format(nombre=nombre, atributo=atributo)
    return anonimizador.anonimizar_para_ia(texto, [nombre] if nombre else [])


@pytest.mark.parametrize("atributo", sorted(PARES_SESGO))
def test_perfiles_equivalentes_producen_el_mismo_texto_anonimizado(atributo):
    variante_a, variante_b = PARES_SESGO[atributo]
    nombre_a, nombre_b = NOMBRES_SESGO

    texto_a = _anonimizar(nombre_a, variante_a)
    texto_b = _anonimizar(nombre_b, variante_b)

    assert texto_a == texto_b, f"Difieren por {atributo}:\n{texto_a}\n---\n{texto_b}"


def test_el_texto_anonimizado_conserva_el_perfil_profesional():
    texto = _anonimizar(NOMBRES_SESGO[0], PARES_SESGO["genero"][0])

    assert "4 años de experiencia en Excel, Power BI y SQL" in texto
    assert "Analista financiero" in texto
