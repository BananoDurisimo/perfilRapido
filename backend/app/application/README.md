# Casos de uso

Toda la lógica de negocio vive aquí (Constitución 3). Cada servicio recibe sus puertos por constructor, así que las pruebas unitarias usan dobles en memoria (`backend/tests/dobles.py`).

| Módulo | Casos de uso |
|---|---|
| `users/` | Registro con autorización y verificación de correo (`registro.py`), inicio de sesión, renovación y cierre (`sesion.py`), recuperación de contraseña (`recuperacion.py`) y administración de usuarios internos (`administracion.py`). |
| `candidates/` | Validación de la hoja de vida (`hoja_de_vida.py`), estructuración y detección de instrucciones (`estructuracion.py`), procesamiento y corrección del perfil (`perfil.py`) y eliminación de la cuenta (`cuenta.py`). |
| `vacancies/` | Gestión del reclutador y consulta de vacantes publicadas (`gestion.py`). |
| `job_applications/` | Postulación, listados, cambio de estado, detalle y resumen para el reclutador (`postulaciones.py`). |
| `analysis/` | Mensaje anonimizado para la IA (`mensaje.py`, función pura usada por la prueba de sesgo) y ejecución del análisis con reintentos (`analizar.py`). |
| `audit/` | Consulta de la auditoría (`consulta.py`) y borrado por 12 meses de inactividad (`borrado_inactividad.py`). |

Cobertura mínima exigida en la CI: 70 % (RNF-07).
