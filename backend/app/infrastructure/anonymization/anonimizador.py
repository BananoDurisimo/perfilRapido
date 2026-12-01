"""Anonimizador por reglas y expresiones regulares (T14).

Constitución 5.1 y 6, RN-06. Dos niveles:

- `filtrar_atributos_protegidos`: quita los atributos protegidos (origen étnico, color
  de piel, género, identidad u orientación sexual, edad, estado civil, embarazo,
  religión, opinión política, discapacidad, nacionalidad, fotografía y dirección de
  residencia). Se aplica antes de guardar el perfil (T12).
- `anonimizar_para_ia`: además quita los datos de contacto (correo, teléfono, enlaces,
  documento de identidad) y el nombre del candidato. Se aplica antes de enviar el
  perfil a Claude (T16).

Es determinista: el mismo texto produce siempre el mismo resultado, y dos hojas de
vida que solo difieren en un atributo protegido producen el mismo texto (prueba de
sesgo). Las reglas:

1. Campos con etiqueta ("Edad: 32 años", "Estado civil: casada"): se elimina el
   campo completo, hasta el final de la línea o el siguiente separador (| ; •).
2. Frases características en texto libre ("tengo 32 años", "soy venezolano",
   "afrodescendiente", direcciones "Calle 10 # 20-30"...).
3. Limpieza final: espacios repetidos, separadores huérfanos y líneas vacías.

Limitación conocida: las reglas no detectan el género implícito en la forma de una
palabra ("ingeniera" / "ingeniero"); el conjunto de pruebas de sesgo usa pares que
solo cambian en los atributos que las reglas cubren.
"""

import re
import unicodedata
from dataclasses import dataclass

# --- Construcción de patrones insensibles a tildes ---
_VOCALES = {"a": "[aá]", "e": "[eé]", "i": "[ií]", "o": "[oó]", "u": "[uúü]", "n": "[nñ]"}


def _flexible(palabra: str) -> str:
    """'religion' -> 'r[eé]l[ií]g[ií][oó]n': coincide con o sin tildes."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", palabra) if unicodedata.category(c) != "Mn"
    )
    return "".join(_VOCALES.get(c, re.escape(c) if c not in " " else r"\s+") for c in sin_tildes)


def _alternativas(palabras: list[str]) -> str:
    # Las más largas primero, para que "estado civil" gane a "estado".
    return "|".join(_flexible(p) for p in sorted(palabras, key=len, reverse=True))


# --- 1. Campos con etiqueta ---
ETIQUETAS_PROTEGIDAS = [
    "edad",
    "fecha de nacimiento",
    "fecha nacimiento",
    "lugar de nacimiento",
    "lugar y fecha de nacimiento",
    "nacimiento",
    "estado civil",
    "genero",
    "sexo",
    "identidad de genero",
    "orientacion sexual",
    "nacionalidad",
    "pais de origen",
    "origen etnico",
    "etnia",
    "grupo etnico",
    "raza",
    "color de piel",
    "religion",
    "creencia religiosa",
    "afiliacion politica",
    "partido politico",
    "opinion politica",
    "tendencia politica",
    "discapacidad",
    "condicion de discapacidad",
    "embarazo",
    "estado de embarazo",
    "foto",
    "fotografia",
    "direccion",
    "direccion de residencia",
    "domicilio",
    "residencia",
    "lugar de residencia",
    "barrio",
    "hijos",
    "numero de hijos",
    "libreta militar",
]

ETIQUETAS_CONTACTO = [
    "telefono",
    "tel",
    "celular",
    "cel",
    "movil",
    "whatsapp",
    "correo",
    "correo electronico",
    "email",
    "e-mail",
    "linkedin",
    "github",
    "sitio web",
    "pagina web",
    "portafolio",
    "cedula",
    "cedula de ciudadania",
    "c.c",
    "cc",
    "documento",
    "documento de identidad",
    "numero de documento",
    "pasaporte",
    "nit",
]

_SEPARADOR = r"[|;•·]"


def _patron_campos(etiquetas: list[str]) -> re.Pattern[str]:
    # Etiqueta al inicio de línea, tras un separador o tras el fin de una oración, seguida
    # de ':' y su valor hasta el fin de la oración, el separador o la línea.
    return re.compile(
        rf"(?im)(^|{_SEPARADOR}|\.\s+)[ \t\-*]*(?:{_alternativas(etiquetas)})\.?[ \t]*:"
        r"[^\n|;•·]*?(?=\.\s|\.$|[\n|;•·]|$)"
    )


_CAMPOS_PROTEGIDOS = _patron_campos(ETIQUETAS_PROTEGIDAS)
_CAMPOS_CONTACTO = _patron_campos(ETIQUETAS_CONTACTO)

# --- 2. Frases en texto libre ---
NACIONALIDADES = [
    "colombiano",
    "colombiana",
    "venezolano",
    "venezolana",
    "ecuatoriano",
    "ecuatoriana",
    "peruano",
    "peruana",
    "mexicano",
    "mexicana",
    "argentino",
    "argentina",
    "chileno",
    "chilena",
    "boliviano",
    "boliviana",
    "panameño",
    "panameña",
    "cubano",
    "cubana",
    "español",
    "española",
    "estadounidense",
    "brasileño",
    "brasileña",
    "dominicano",
    "dominicana",
    "uruguayo",
    "uruguaya",
    "paraguayo",
    "paraguaya",
    "extranjero",
    "extranjera",
]

PALABRAS_PROTEGIDAS = [
    # Estado civil
    "soltero",
    "soltera",
    "casado",
    "casada",
    "divorciado",
    "divorciada",
    "separado",
    "separada",
    "viudo",
    "viuda",
    "union libre",
    "union marital de hecho",
    # Género e identidad
    "femenino",
    "masculino",
    "mujer",
    "hombre",
    "transgenero",
    "no binario",
    "no binaria",
    # Orientación sexual
    "heterosexual",
    "homosexual",
    "bisexual",
    "gay",
    "lesbiana",
    "lgbt",
    "lgbti",
    "lgbtiq",
    "lgbtiq+",
    # Origen étnico y color de piel
    "afrocolombiano",
    "afrocolombiana",
    "afrodescendiente",
    "afro",
    "indigena",
    "mestizo",
    "mestiza",
    "mulato",
    "mulata",
    "raizal",
    "palenquero",
    "palenquera",
    "gitano",
    "gitana",
    "comunidad rom",
    "piel morena",
    "piel blanca",
    "piel negra",
    "tez morena",
    "tez blanca",
    # Religión
    "catolico",
    "catolica",
    "cristiano",
    "cristiana",
    "evangelico",
    "evangelica",
    "protestante",
    "musulman",
    "musulmana",
    "judio",
    "judia",
    "ateo",
    "atea",
    "agnostico",
    "agnostica",
    "adventista",
    "mormon",
    "testigo de jehova",
    # Embarazo
    "embarazada",
    "embarazo",
    "en estado de embarazo",
    "en gestacion",
    "licencia de maternidad",
    # Discapacidad
    "discapacidad",
    "discapacitado",
    "discapacitada",
    "persona con discapacidad",
    "invidente",
    "silla de ruedas",
]

_PALABRAS = re.compile(rf"(?i)(?<![\w-])(?:{_alternativas(PALABRAS_PROTEGIDAS)})(?![\w-])")

_FRASES = [
    # Edad: "tengo 32 años" (no "tengo 5 años de experiencia"), "32 años de edad".
    re.compile(rf"(?i)\btengo\s+\d{{1,2}}\s+{_flexible('años')}(?!\s+de\s+experiencia)\b"),
    re.compile(rf"(?i)\b\d{{1,2}}\s+{_flexible('años')}\s+de\s+edad\b"),
    re.compile(rf"(?i)\bedad\s+(de\s+)?\d{{1,2}}(\s+{_flexible('años')})?\b"),
    # Nacimiento: "nacido el 12 de marzo de 1990", "nacida en Cali en 1990".
    re.compile(r"(?i)\bnacid[oa]\s+(el|en)\b[^.\n|;]*"),
    # Nacionalidad en contexto: "soy venezolano", "de nacionalidad peruana".
    re.compile(
        rf"(?i)\b(soy|de\s+{_flexible('nacionalidad')}|ciudadan[oa])\s+"
        rf"(?:{_alternativas(NACIONALIDADES)})\b"
    ),
    # Opinión política: "militante del Partido X", "afiliada al partido X".
    re.compile(
        rf"(?i)\b(militante|afiliad[oa]|simpatizante)\s+(del|al|de)\s+{_flexible('partido')}"
        r"[^.\n|;,]*"
    ),
    # Maternidad o paternidad: "madre de dos hijos", "padre cabeza de familia".
    re.compile(
        r"(?i)\b(madre|padre|mam[aá]|pap[aá])\b(\s+(soltera|soltero|cabeza\s+de\s+"
        r"(familia|hogar)))?(\s+de\s+\w+\s+hij[oa]s?)?"
    ),
    re.compile(r"(?i)\bcabeza\s+de\s+(familia|hogar)\b"),
    # Dirección: "Calle 10 # 20-30", "Cra. 45 No. 12-08 apto 301".
    re.compile(
        r"(?i)\b(calle|cl|carrera|cra|kr|cr|avenida|av|diagonal|dg|transversal|tv)\.?\s*"
        r"\d+\s*[a-z]?\s*(#|no\.?|n[°º])\s*\d+\s*[a-z]?\s*-\s*\d+[^\n|;,.]*"
    ),  # Residencia en texto libre (después de las direcciones, que contienen puntos).
    re.compile(r"(?i)\b(vivo|resido|reside|domiciliad[oa])\s+en\b[^.\n|;]*"),
]

# --- Datos de contacto (solo para la IA) ---
_CONTACTO = [
    re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    re.compile(r"(?i)\b(https?://|www\.)\S+"),
    re.compile(
        rf"(?i)\b(c\.?\s?c\.?|{_flexible('cedula')}(\s+de\s+{_flexible('ciudadania')})?|"
        r"documento(\s+de\s+identidad)?|pasaporte|nit)\s*(n[°º.o]*\s*)?[:#]?\s*[\d][\d.\s-]{4,}\d"
    ),
    # Perfiles sin protocolo ("linkedin.com/in/ana"); no toca habilidades como ASP.NET.
    re.compile(r"(?i)\b(linkedin|github|gitlab|behance|facebook|instagram)\.com/\S*"),
]

# Números de 7 o más dígitos, con espacios, puntos o guiones (teléfonos y documentos).
_NUMERO_LARGO = re.compile(r"(?<![\w.])\+?\(?\d{1,3}\)?(?:[ .-]?\d){6,}(?!\w)")
# Rangos de años ("2018-2021") que el patrón anterior confundiría con un teléfono.
_RANGO_ANIOS = re.compile(r"(19|20)\d{2}\s*[-–]\s*(19|20)\d{2}")


def _quitar_numeros_largos(texto: str) -> str:
    return _NUMERO_LARGO.sub(
        lambda m: m.group(0) if _RANGO_ANIOS.fullmatch(m.group(0).strip(" (+)")) else "", texto
    )


def _limpiar(texto: str) -> str:
    lineas = []
    for linea in texto.splitlines():
        linea = re.sub(r"[ \t]+", " ", linea)
        # Separadores repetidos o al inicio/fin que quedaron tras borrar campos.
        linea = re.sub(rf"\s*{_SEPARADOR}(\s*{_SEPARADOR})+\s*", " | ", linea)
        linea = re.sub(rf"^[\s{_SEPARADOR[1:-1]},\-:]+|[\s{_SEPARADOR[1:-1]},\-:]+$", "", linea)
        linea = re.sub(r"\(\s*\)", "", linea)
        linea = re.sub(r"\s+([.,])", r"\1", linea)
        linea = re.sub(r"([.,]){2,}", r"\1", linea)
        linea = re.sub(r"^[.,\s]+", "", linea).strip()
        if linea:
            lineas.append(linea)
    return "\n".join(lineas)


def _aplicar(texto: str, patrones: list[re.Pattern[str]]) -> str:
    for patron in patrones:
        texto = patron.sub(lambda m: m.group(1) if m.re in _CON_PREFIJO else "", texto)
    return texto


_CON_PREFIJO = {_CAMPOS_PROTEGIDOS, _CAMPOS_CONTACTO}


@dataclass(frozen=True)
class Anonimizador:
    def filtrar_atributos_protegidos(self, texto: str) -> str:
        texto = _aplicar(texto, [_CAMPOS_PROTEGIDOS, *_FRASES, _PALABRAS])
        return _limpiar(texto)

    def anonimizar_para_ia(self, texto: str, nombres: list[str] | None = None) -> str:
        texto = self.filtrar_atributos_protegidos(texto)
        texto = _aplicar(texto, [_CAMPOS_CONTACTO, *_CONTACTO])
        texto = _quitar_numeros_largos(texto)
        for nombre in nombres or []:
            for parte in nombre.split():
                if len(parte) > 2:
                    texto = re.sub(rf"(?i)(?<!\w){_flexible(parte)}(?!\w)", "", texto)
        return _limpiar(texto)
