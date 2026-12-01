"""Pruebas de los proveedores simulados para las pruebas de extremo a extremo (T26)."""

import json

from app.application.analysis.mensaje import construir_mensaje
from app.domain.analysis.entities import DatosParaAnalisis, NivelCoincidencia, VacanteParaAnalisis
from app.infrastructure.ai.simulado import ProveedorSimulado
from app.infrastructure.anonymization.anonimizador import Anonimizador
from app.infrastructure.email.archivo import EnviadorArchivo
from app.interfaces.api import dependencies


def _mensaje(habilidades_perfil: list[str], requeridas: list[str]) -> str:
    datos = DatosParaAnalisis(
        "Ana Prueba",
        None,
        "Analista de datos",
        None,
        habilidades_perfil,
        VacanteParaAnalisis("Analista", "Vacante de prueba", None, None, requeridas),
    )
    return construir_mensaje(datos, Anonimizador())


def test_el_proveedor_simulado_compara_habilidades():
    alto = ProveedorSimulado().analizar(_mensaje(["sql", "python"], ["sql", "python"]))
    bajo = ProveedorSimulado().analizar(_mensaje(["excel"], ["sql", "python", "r"]))

    assert alto.nivel_coincidencia == NivelCoincidencia.ALTO
    assert alto.habilidades_detectadas == ["sql", "python"]
    assert bajo.nivel_coincidencia == NivelCoincidencia.BAJO


def test_el_correo_simulado_escribe_el_enlace(tmp_path):
    archivo = tmp_path / "correos.jsonl"
    enviador = EnviadorArchivo(str(archivo))

    enviador.enviar_verificacion("Ana", "ana@ejemplo.test", "http://localhost/verificar?token=a")
    enviador.enviar_recuperacion("Ana", "ana@ejemplo.test", "http://localhost/restablecer?token=b")

    lineas = [json.loads(linea) for linea in archivo.read_text(encoding="utf-8").splitlines()]
    assert [linea["tipo"] for linea in lineas] == ["verificacion", "recuperacion"]
    assert lineas[0]["enlace"].endswith("token=a")


def test_los_simulados_solo_se_activan_con_sus_variables(monkeypatch, tmp_path):
    for funcion in (
        dependencies.obtener_configuracion,
        dependencies.obtener_proveedor_ia,
        dependencies.obtener_enviador_correo,
    ):
        funcion.cache_clear()
    monkeypatch.setenv("PROVEEDOR_IA", "simulado")
    monkeypatch.setenv("CORREO_SIMULADO_ARCHIVO", str(tmp_path / "c.jsonl"))
    try:
        assert isinstance(dependencies.obtener_proveedor_ia(), ProveedorSimulado)
        assert isinstance(dependencies.obtener_enviador_correo(), EnviadorArchivo)
    finally:
        for funcion in (
            dependencies.obtener_configuracion,
            dependencies.obtener_proveedor_ia,
            dependencies.obtener_enviador_correo,
        ):
            funcion.cache_clear()
