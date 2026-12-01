"""Pruebas de la carga de `backend/.env` (T29)."""

import os

from app.entorno import cargar_archivo_env


def test_carga_variables_sin_pisar_las_definidas(tmp_path, monkeypatch):
    archivo = tmp_path / ".env"
    archivo.write_text(
        "# comentario\n"
        "PR_PRUEBA_A=valor-a\n"
        'PR_PRUEBA_B="con comillas"\n'
        "PR_PRUEBA_C=del-archivo\n"
        "PR_PRUEBA_VACIA=\n"
        "linea sin igual\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("PR_PRUEBA_A", raising=False)
    monkeypatch.delenv("PR_PRUEBA_B", raising=False)
    monkeypatch.delenv("PR_PRUEBA_VACIA", raising=False)
    monkeypatch.setenv("PR_PRUEBA_C", "del-entorno")

    cargar_archivo_env(archivo)

    assert os.environ["PR_PRUEBA_A"] == "valor-a"
    assert os.environ["PR_PRUEBA_B"] == "con comillas"
    assert os.environ["PR_PRUEBA_C"] == "del-entorno"
    assert "PR_PRUEBA_VACIA" not in os.environ
    for nombre in ("PR_PRUEBA_A", "PR_PRUEBA_B"):
        monkeypatch.delenv(nombre)


def test_sin_archivo_no_hace_nada(tmp_path):
    cargar_archivo_env(tmp_path / "no-existe.env")


def test_la_url_del_frontend_sin_esquema_usa_https(monkeypatch):
    from app.interfaces.api.config import leer_configuracion

    monkeypatch.setenv("FRONTEND_URL", "perfilrapido-web.onrender.com/")
    assert leer_configuracion().url_frontend == "https://perfilrapido-web.onrender.com"
    monkeypatch.setenv("FRONTEND_URL", "http://localhost:3000")
    assert leer_configuracion().url_frontend == "http://localhost:3000"
