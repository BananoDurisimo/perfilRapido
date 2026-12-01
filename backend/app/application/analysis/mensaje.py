"""Construcción del mensaje que se envía a la IA (T16; prueba de sesgo en T27).

El perfil va anonimizado (sin atributos protegidos, contacto ni nombre) y delimitado
entre etiquetas como datos, nunca como instrucciones (Constitución 5.2). Es una
función pura: el mismo perfil y la misma vacante producen siempre el mismo mensaje.
"""

from app.domain.analysis.entities import DatosParaAnalisis
from app.domain.analysis.ports import AnonimizadorIA


def _perfil_en_texto(datos: DatosParaAnalisis) -> str:
    secciones = [
        ("Formación", datos.formacion),
        ("Experiencia", datos.experiencia),
        ("Certificaciones", datos.certificaciones),
        ("Habilidades", ", ".join(datos.habilidades) if datos.habilidades else None),
    ]
    return "\n\n".join(f"{titulo}:\n{texto}" for titulo, texto in secciones if texto)


def _neutralizar_etiquetas(texto: str) -> str:
    """Evita que el contenido cierre o abra las etiquetas que delimitan los datos."""
    return texto.replace("<", "‹").replace(">", "›")


def construir_mensaje(datos: DatosParaAnalisis, anonimizador: AnonimizadorIA) -> str:
    perfil = anonimizador.anonimizar_para_ia(_perfil_en_texto(datos), [datos.nombre_candidato])
    vacante = datos.vacante
    requisitos = [
        f"Cargo: {vacante.cargo}",
        f"Descripción: {vacante.descripcion}",
        f"Formación requerida: {vacante.formacion_requerida or 'No especificada'}",
        f"Experiencia requerida: {vacante.experiencia_requerida or 'No especificada'}",
        "Habilidades requeridas: "
        + (", ".join(vacante.habilidades_requeridas) or "No especificadas"),
    ]
    return (
        "Compara el perfil profesional anonimizado con los requisitos de la vacante.\n\n"
        "<vacante>\n"
        + _neutralizar_etiquetas("\n".join(requisitos))
        + "\n</vacante>\n\n<perfil>\n"
        + _neutralizar_etiquetas(perfil or "(El perfil no tiene información profesional.)")
        + "\n</perfil>"
    )
