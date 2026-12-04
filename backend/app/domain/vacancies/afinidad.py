"""Orden de las vacantes según el perfil del candidato (RF-07).

Es una comparación de palabras, determinista y sin IA: no usa el análisis de las
postulaciones ni atributos protegidos. La API devuelve todas con la marca de recomendada;
la pantalla del candidato muestra por defecto solo las recomendadas (relacionadas con su
hoja de vida) y deja ver todas. No interviene en la selección (Constitución 5.3).

Se comparan los textos originales y sus traducciones, para que una hoja de vida en inglés
también encuentre las ofertas escritas en español. Cuenta la versión que más se parezca.
"""

import re
import unicodedata

from app.domain.candidates.entities import DatosPerfil
from app.domain.vacancies.entities import TextosVacante, Vacante

# Desde este puntaje la oferta se marca como recomendada.
PUNTAJE_RECOMENDADA = 0.4

PESO_REQUISITOS, PESO_CARGO, PESO_DESCRIPCION = 0.6, 0.28, 0.12

# Palabras frecuentes que no dicen nada del oficio.
_VACIAS = frozenset(
    """
    de del la las el los un una unos unas y o u e en con para por al se su sus que como
    anos ano meses mensual mensuales afines profesional experiencia trabajo equipo empresa
    nuestra nuestro nuestros nivel avanzado avanzada intermedio basico gestion manejo area
    the a an and or of in on for with to at our your years year experience work team
    professional related field advanced intermediate basic management
    """.split()
)
_CORTAS = frozenset({"r", "c", "c#", "go", "ux", "ui", "ti", "it"})


def _sin_tildes(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def raices(texto: str | None) -> set[str]:
    """Palabras con significado, recortadas para igualar género, número y derivados."""
    # "Enfermero(a)" es una sola palabra.
    limpio = re.sub(r"\([ao]s?\)", "", _sin_tildes(texto or ""))
    palabras = re.findall(r"[a-z0-9+#]+", limpio)
    return {
        p[:6] if len(p) > 6 else p.rstrip("s") or p
        for p in palabras
        if p not in _VACIAS and (len(p) > 2 or p in _CORTAS)
    }


def _proporcion(buscadas: set[str], disponibles: set[str]) -> float:
    return len(buscadas & disponibles) / len(buscadas) if buscadas else 0.0


def _puntaje_textos(textos: TextosVacante, habilidades: set[str], perfil: set[str]) -> float:
    cargo = _proporcion(raices(textos.cargo), perfil)
    descripcion = _proporcion(raices(textos.descripcion), perfil)
    valores = []
    for requisito in textos.requisitos:
        buscadas = raices(requisito.habilidad)
        if not buscadas:
            continue
        # Declarada como habilidad vale completo; mencionada en la experiencia, un poco menos.
        valores.append(max(_proporcion(buscadas, habilidades), 0.8 * _proporcion(buscadas, perfil)))
    if not valores:
        return (PESO_CARGO * cargo + PESO_DESCRIPCION * descripcion) / (
            PESO_CARGO + PESO_DESCRIPCION
        )
    requisitos = sum(valores) / len(valores)
    return PESO_REQUISITOS * requisitos + PESO_CARGO * cargo + PESO_DESCRIPCION * descripcion


def puntaje(perfil: DatosPerfil, vacante: Vacante) -> float:
    """Entre 0 y 1: qué tanto se parece la oferta al perfil."""
    habilidades: set[str] = set().union(*(raices(h) for h in perfil.habilidades))
    texto = " ".join(t for t in (perfil.formacion, perfil.experiencia, perfil.certificaciones) if t)
    todo = habilidades | raices(texto)
    if not todo:
        return 0.0
    versiones = [vacante.textos, *(vacante.traducciones or {}).values()]
    return max(_puntaje_textos(v, habilidades, todo) for v in versiones)


def ordenar_por_perfil(
    vacantes: list[Vacante], perfil: DatosPerfil | None
) -> list[tuple[Vacante, bool]]:
    """Vacantes con la marca de recomendada, de mayor a menor afinidad.

    Sin perfil se conserva el orden recibido (por fecha), que también desempata.
    """
    if perfil is None:
        return [(v, False) for v in vacantes]
    con_puntaje = [(v, round(puntaje(perfil, v), 4)) for v in vacantes]
    con_puntaje.sort(key=lambda par: par[1], reverse=True)  # sort es estable.
    return [(v, p >= PUNTAJE_RECOMENDADA) for v, p in con_puntaje]
