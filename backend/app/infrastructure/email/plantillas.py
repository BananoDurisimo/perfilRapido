# ruff: noqa: E501 - el HTML de correo usa estilos en línea largos a propósito.
"""Plantillas de los correos transaccionales, con la identidad visual del aplicativo.

Los correos usan tablas y estilos en línea porque muchos clientes (Outlook, Gmail)
ignoran el CSS moderno. Colores de la marca: azul #0369A1, texto #0F2A3D, fondo
#F5F9FC. Las fuentes de la web no siempre cargan en el correo, por eso la lista
termina en Arial. Cada correo trae también una versión en texto plano.

Constitución 6: solo se usan el nombre del destinatario, el enlace y, en los correos de la
decisión, el cargo y los datos del encuentro; nunca datos de la hoja de vida.
"""

from dataclasses import dataclass
from datetime import date, time
from html import escape

from app.domain.job_applications.entities import Encuentro

AZUL = "#0369A1"
AZUL_OSCURO = "#0C4A6E"
TINTA = "#0F2A3D"
GRIS = "#475569"
FONDO = "#F5F9FC"
FUENTE = "'Poppins','Open Sans','Segoe UI',Arial,sans-serif"


DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
MESES = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)


def _fecha_larga(fecha: date) -> str:
    return f"{DIAS[fecha.weekday()]} {fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"


def _hora_corta(hora: time) -> str:
    return f"{hora.hour % 12 or 12}:{hora.minute:02d} {'a. m.' if hora.hour < 12 else 'p. m.'}"


@dataclass(frozen=True)
class Correo:
    asunto: str
    html: str
    texto: str


def _plantilla(
    *,
    asunto: str,
    preencabezado: str,
    titulo: str,
    nombre: str,
    parrafo: str,
    boton: str,
    enlace: str,
    nota: str,
    cierre: str,
    detalles: tuple[tuple[str, str], ...] = (),
) -> Correo:
    nombre_html = escape(nombre)
    enlace_html = escape(enlace, quote=True)
    detalles_html = "".join(
        f'<tr><td style="padding:10px 0;border-bottom:1px solid #E2E8F0;font-size:13px;line-height:1.5;color:{GRIS};width:110px;vertical-align:top;">{escape(clave)}</td>'
        f'<td style="padding:10px 0;border-bottom:1px solid #E2E8F0;font-size:16px;line-height:1.5;font-weight:700;color:{TINTA};">{escape(valor)}</td></tr>'
        for clave, valor in detalles
    )
    if detalles_html:
        detalles_html = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 28px 0;font-family:{FUENTE};">{detalles_html}</table>\n'
    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>{escape(asunto)}</title>
</head>
<body style="margin:0;padding:0;background-color:{FONDO};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{escape(preencabezado)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{FONDO};">
<tr><td align="center" style="padding:32px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;">
<tr><td style="padding:0 4px 16px 4px;font-family:{FUENTE};">
<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="36" height="36" align="center" valign="middle" bgcolor="{AZUL}" style="width:36px;height:36px;border-radius:10px;background-color:{AZUL};color:#ffffff;font-size:18px;font-weight:700;font-family:{FUENTE};">P</td>
<td style="padding-left:10px;font-size:18px;font-weight:700;color:{TINTA};font-family:{FUENTE};">PerfilRápido</td>
</tr></table>
</td></tr>
<tr><td bgcolor="#ffffff" style="background-color:#ffffff;border:1px solid #E2E8F0;border-radius:16px;overflow:hidden;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr><td height="6" bgcolor="{AZUL}" style="height:6px;line-height:6px;font-size:0;background-color:{AZUL};background-image:linear-gradient(90deg,#0EA5E9,{AZUL},#10B981);">&nbsp;</td></tr>
<tr><td style="padding:36px 36px 8px 36px;font-family:{FUENTE};">
<h1 style="margin:0 0 16px 0;font-size:24px;line-height:1.3;font-weight:700;color:{TINTA};">{escape(titulo)}</h1>
<p style="margin:0 0 12px 0;font-size:16px;line-height:1.6;color:{TINTA};">Hola {nombre_html}:</p>
<p style="margin:0 0 28px 0;font-size:16px;line-height:1.6;color:{GRIS};">{escape(parrafo)}</p>
{detalles_html}<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td align="center" bgcolor="{AZUL}" style="border-radius:12px;background-color:{AZUL};">
<a href="{enlace_html}" target="_blank" style="display:inline-block;padding:14px 28px;font-family:{FUENTE};font-size:16px;font-weight:700;color:#ffffff;text-decoration:none;border-radius:12px;">{escape(boton)}</a>
</td></tr></table>
</td></tr>
<tr><td style="padding:24px 36px 8px 36px;font-family:{FUENTE};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td bgcolor="#F0F9FF" style="background-color:#F0F9FF;border:1px solid #BAE6FD;border-radius:12px;padding:14px 16px;font-size:14px;line-height:1.5;color:{AZUL_OSCURO};">{escape(nota)}</td>
</tr></table>
</td></tr>
<tr><td style="padding:20px 36px 32px 36px;font-family:{FUENTE};">
<p style="margin:0 0 6px 0;font-size:13px;line-height:1.5;color:{GRIS};">Si el botón no funciona, copie y pegue este enlace en su navegador:</p>
<p style="margin:0;font-size:13px;line-height:1.5;word-break:break-all;"><a href="{enlace_html}" target="_blank" style="color:{AZUL};text-decoration:underline;">{enlace_html}</a></p>
</td></tr>
</table>
</td></tr>
<tr><td align="center" style="padding:20px 16px 0 16px;font-family:{FUENTE};font-size:12px;line-height:1.6;color:#64748B;">
{escape(cierre)}<br>
PerfilRápido · Apoyo a la selección de personal con decisión humana.
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""
    texto = (
        f"{titulo}\n\n"
        f"Hola {nombre}:\n\n"
        f"{parrafo}\n\n"
        + "".join(f"{clave}: {valor}\n" for clave, valor in detalles)
        + ("\n" if detalles else "")
        + f"{boton}: {enlace}\n\n"
        f"{nota}\n\n"
        f"{cierre}\n"
        "PerfilRápido · Apoyo a la selección de personal con decisión humana.\n"
    )
    return Correo(asunto=asunto, html=html, texto=texto)


def correo_verificacion(nombre: str, enlace: str) -> Correo:
    return _plantilla(
        asunto="Verifica tu correo en PerfilRápido",
        preencabezado="Activa tu cuenta con un clic para empezar a postularte.",
        titulo="Confirma tu correo",
        nombre=nombre,
        parrafo=(
            "Gracias por crear tu cuenta en PerfilRápido. Para activarla y empezar a "
            "postularte a vacantes, confirma tu correo con el botón."
        ),
        boton="Verificar mi correo",
        enlace=enlace,
        nota="El enlace vence en 24 horas y solo se puede usar una vez.",
        cierre="Si no creaste esta cuenta, ignora este mensaje.",
    )


def correo_recuperacion(nombre: str, enlace: str) -> Correo:
    return _plantilla(
        asunto="Restablece tu contraseña de PerfilRápido",
        preencabezado="Elige una nueva contraseña para tu cuenta.",
        titulo="Restablece tu contraseña",
        nombre=nombre,
        parrafo=(
            "Recibimos una solicitud para restablecer la contraseña de tu cuenta. "
            "Usa el botón para elegir una nueva."
        ),
        boton="Restablecer mi contraseña",
        enlace=enlace,
        nota="El enlace vence en 1 hora y solo se puede usar una vez.",
        cierre="Si no la solicitaste, ignora este mensaje: tu contraseña no cambia.",
    )


def correo_seleccionado(nombre: str, cargo: str, encuentro: Encuentro, enlace: str) -> Correo:
    return _plantilla(
        asunto="Fuiste seleccionado en PerfilRápido",
        preencabezado="Consulta la dirección, la fecha y la hora del encuentro.",
        titulo="¡Felicitaciones! Tu postulación fue seleccionada",
        nombre=nombre,
        parrafo=(
            f"El equipo de selección revisó tu postulación a {cargo} y decidió seleccionarte. "
            "Te esperamos en este encuentro:"
        ),
        detalles=(
            ("Dirección", encuentro.direccion),
            ("Fecha", _fecha_larga(encuentro.fecha)),
            ("Hora", f"{_hora_corta(encuentro.hora)} (hora de Colombia)"),
            ("Teléfono", encuentro.telefono),
        ),
        boton="Ver mis postulaciones",
        enlace=enlace,
        nota="Si no puedes asistir o tienes preguntas, comunícate al teléfono indicado.",
        cierre="Recibes este correo porque te postulaste a esta vacante.",
    )


def correo_no_seleccionado(nombre: str, cargo: str, enlace: str) -> Correo:
    return _plantilla(
        asunto="Resultado de tu postulación en PerfilRápido",
        preencabezado="Ya hay una respuesta para tu postulación.",
        titulo="Resultado de tu postulación",
        nombre=nombre,
        parrafo=(
            f"Gracias por tu interés en la vacante {cargo}. Después de revisar tu postulación, "
            "el equipo de selección decidió no continuar con tu perfil en este proceso."
        ),
        boton="Ver mis postulaciones",
        enlace=enlace,
        nota="La decisión la tomó una persona. Puedes postularte a otras vacantes cuando quieras.",
        cierre="Recibes este correo porque te postulaste a esta vacante.",
    )
