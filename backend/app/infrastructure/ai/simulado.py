"""Proveedor de IA simulado para pruebas de extremo a extremo (T26).

Se activa con `PROVEEDOR_IA=simulado`. No llama a ninguna API: compara las habilidades
requeridas de la vacante con el perfil anonimizado y devuelve un resultado
determinista con el mismo formato que Claude. Nunca debe usarse en producción.
"""

import re
from dataclasses import replace

from app.domain.analysis.entities import (
    NivelCoincidencia,
    ResultadoAnalisis,
    TraduccionAnalisis,
)
from app.domain.vacancies.entities import TextosVacante


def _bloque(mensaje: str, etiqueta: str) -> str:
    coincidencia = re.search(rf"<{etiqueta}>(.*?)</{etiqueta}>", mensaje, re.DOTALL)
    return coincidencia.group(1) if coincidencia else ""


class ProveedorSimulado:
    def analizar(self, mensaje: str) -> ResultadoAnalisis:
        vacante = _bloque(mensaje, "vacante")
        perfil = _bloque(mensaje, "perfil").lower()
        linea = re.search(r"Habilidades requeridas: (.*)", vacante)
        requeridas = [
            h.strip()
            for h in (linea.group(1) if linea else "").split(",")
            if h.strip() and h.strip() != "No especificadas"
        ]
        encontradas = [h for h in requeridas if h.lower() in perfil]

        proporcion = len(encontradas) / len(requeridas) if requeridas else 0.5
        if proporcion >= 0.7:
            nivel = NivelCoincidencia.ALTO
        elif proporcion >= 0.4:
            nivel = NivelCoincidencia.MEDIO
        else:
            nivel = NivelCoincidencia.BAJO

        return ResultadoAnalisis(
            resumen="Análisis simulado del perfil profesional (entorno de pruebas).",
            habilidades_detectadas=encontradas,
            nivel_coincidencia=nivel,
            explicacion=(
                f"Cumple {len(encontradas)} de {len(requeridas)} habilidades requeridas"
                + (f": {', '.join(encontradas)}." if encontradas else ".")
            ),
            traduccion_en=TraduccionAnalisis(
                resumen="Simulated analysis of the professional profile (test environment).",
                habilidades_detectadas=encontradas,
                explicacion=(
                    f"Meets {len(encontradas)} of {len(requeridas)} required skills"
                    + (f": {', '.join(encontradas)}." if encontradas else ".")
                ),
            ),
        )

    def traducir_analisis(self, resultado: ResultadoAnalisis) -> TraduccionAnalisis:
        return TraduccionAnalisis(
            f"[EN] {resultado.resumen}",
            list(resultado.habilidades_detectadas),
            f"[EN] {resultado.explicacion}",
        )

    def traducir_vacante(self, textos: TextosVacante) -> dict[str, TextosVacante]:
        ingles = replace(
            textos, cargo=f"[EN] {textos.cargo}", descripcion=f"[EN] {textos.descripcion}"
        )
        return {"es": textos, "en": ingles}
