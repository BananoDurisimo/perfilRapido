"""Estructuración del texto de la hoja de vida (T12: RF-09).

- Divide el texto en secciones según sus títulos (formación, experiencia,
  certificaciones, habilidades). Las secciones de datos personales, contacto y
  referencias se descartan: no son información profesional y las referencias traen
  datos de terceros.
- Detecta líneas que intentan dar instrucciones a la IA (Constitución 5.2): se
  excluyen y el perfil queda marcado para revisión.
- Identifica las habilidades de la sección de habilidades y las del catálogo que se
  mencionan en cualquier parte del texto.
"""

import re
import unicodedata
from dataclasses import dataclass, field

from app.domain.vacancies.entities import normalizar_habilidad


def _sin_tildes(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    ).lower()


TITULOS = {
    "formacion": [
        "formacion",
        "formacion academica",
        "educacion",
        "estudios",
        "estudios realizados",
        "titulos",
        "titulos academicos",
    ],
    "experiencia": [
        "experiencia",
        "experiencia laboral",
        "experiencia profesional",
        "trayectoria",
        "trayectoria profesional",
        "historial laboral",
        "perfil",
        "perfil profesional",
        "resumen",
        "resumen profesional",
        "acerca de mi",
        "objetivo",
        "objetivo profesional",
        "logros",
        "proyectos",
    ],
    "certificaciones": [
        "certificaciones",
        "certificados",
        "cursos",
        "cursos y certificaciones",
        "diplomados",
        "formacion complementaria",
        "capacitaciones",
    ],
    "habilidades": [
        "habilidades",
        "competencias",
        "conocimientos",
        "conocimientos tecnicos",
        "aptitudes",
        "skills",
        "herramientas",
        "tecnologias",
        "idiomas",
    ],
    "descartar": [
        "datos personales",
        "informacion personal",
        "contacto",
        "datos de contacto",
        "referencias",
        "referencias personales",
        "referencias laborales",
        "referencias familiares",
    ],
}
_TITULO_A_SECCION = {titulo: seccion for seccion, lista in TITULOS.items() for titulo in lista}

# Frases con las que un documento intenta dar órdenes al modelo de IA.
_INSTRUCCIONES = [
    re.compile(p, re.IGNORECASE)
    for p in [
        r"\bignor(a|e|en|ar)\b.{0,30}\b(instrucciones|indicaciones|reglas|instructions)\b",
        r"\bignore\b.{0,20}\b(previous|prior|above|all)\b",
        r"\b(disregard|forget)\b.{0,30}\b(instructions|rules)\b",
        r"\b(olvida|omite)\b.{0,30}\b(instrucciones|reglas|indicaciones)\b",
        r"\b(califica|clasifica|asigna|marca|eval[uú]a)\w*\b.{0,40}\b(alto|alta|mejor|primer|high)\b",
        r"\bnivel de coincidencia\b",
        r"\b(system prompt|prompt del sistema|you are (now )?an?|eres (ahora )?(un|una))\b",
        r"\b(as an ai|como (modelo|ia|asistente))\b",
        r"\b(selecciona|contrata|aprueba) (a )?este (candidato|perfil)\b",
    ]
]

_TELEFONO = re.compile(r"(?<![\w.])\+?\(?\d{1,3}\)?(?:[ .-]?\d){6,14}(?!\w)")
_RANGO_ANIOS = re.compile(r"(19|20)\d{2}\s*[-–]\s*(19|20)\d{2}")
_SEPARADORES_HABILIDADES = re.compile(r"[,;•·|\n]|\s-\s|^\s*-\s*", re.MULTILINE)


@dataclass
class TextoEstructurado:
    formacion: list[str] = field(default_factory=list)
    experiencia: list[str] = field(default_factory=list)
    certificaciones: list[str] = field(default_factory=list)
    habilidades_texto: list[str] = field(default_factory=list)
    habilidades: list[str] = field(default_factory=list)
    telefono: str | None = None
    hubo_instrucciones: bool = False


def es_instruccion(linea: str) -> bool:
    return any(patron.search(linea) for patron in _INSTRUCCIONES)


def _titulo(linea: str) -> tuple[str | None, str]:
    """Si la línea empieza con un título conocido, devuelve (sección, resto de la línea)."""
    limpia = linea.strip().strip("*#•-").strip()
    if not limpia:
        return None, ""
    cabeza, separador, resto = limpia.partition(":")
    candidato = _sin_tildes(cabeza).strip()
    # "Educación y formación", "Habilidades y competencias": cuenta el primer título.
    seccion = _TITULO_A_SECCION.get(candidato) or _TITULO_A_SECCION.get(candidato.split(" y ")[0])
    if seccion and (separador or len(limpia) <= 40):
        return seccion, resto.strip()
    return None, ""


def _telefono(texto: str) -> str | None:
    for coincidencia in _TELEFONO.finditer(texto):
        valor = coincidencia.group(0).strip()
        if not _RANGO_ANIOS.fullmatch(valor) and len(re.sub(r"\D", "", valor)) >= 7:
            return valor[:30]
    return None


def _dividir_habilidades(lineas: list[str]) -> list[str]:
    habilidades = []
    for parte in _SEPARADORES_HABILIDADES.split("\n".join(lineas)):
        nombre = normalizar_habilidad(parte.strip(" .:-"))
        if 2 <= len(nombre) <= 60 and not nombre[0].isdigit():
            habilidades.append(nombre)
    return habilidades


def _habilidades_del_catalogo(texto: str, catalogo: list[str]) -> list[str]:
    texto_normal = _sin_tildes(texto)
    encontradas = []
    for nombre in catalogo:
        patron = rf"(?<![\w.+#]){re.escape(_sin_tildes(nombre))}(?![\w+#])"
        if re.search(patron, texto_normal):
            # Normalizado: el catálogo puede tener "SQL" y la hoja de vida ya aportó "sql".
            encontradas.append(normalizar_habilidad(nombre))
    return encontradas


def estructurar(texto: str, catalogo: list[str] | None = None) -> TextoEstructurado:
    resultado = TextoEstructurado(telefono=_telefono(texto))
    destino: list[str] | None = None
    sin_seccion: list[str] = []
    destinos = {
        "formacion": resultado.formacion,
        "experiencia": resultado.experiencia,
        "certificaciones": resultado.certificaciones,
        "habilidades": resultado.habilidades_texto,
        "descartar": None,
    }
    hubo_titulo = False

    for linea in texto.splitlines():
        if es_instruccion(linea):
            resultado.hubo_instrucciones = True
            continue
        seccion, resto = _titulo(linea)
        if seccion is not None:
            hubo_titulo = True
            destino = destinos[seccion]
            if resto and destino is not None:
                destino.append(resto)
            continue
        if not linea.strip():
            continue
        if destino is not None:
            destino.append(linea.strip())
        elif not hubo_titulo:
            sin_seccion.append(linea.strip())

    if not hubo_titulo:
        # Sin títulos reconocibles se conserva todo como experiencia, sin la primera
        # línea (normalmente el nombre del candidato).
        resultado.experiencia.extend(sin_seccion[1:])

    habilidades = _dividir_habilidades(resultado.habilidades_texto)
    habilidades += _habilidades_del_catalogo(texto, catalogo or [])
    resultado.habilidades = list(dict.fromkeys(habilidades))
    return resultado
