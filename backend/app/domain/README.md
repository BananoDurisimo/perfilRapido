# Dominio

Entidades, reglas y puertos (interfaces) de cada módulo. No depende de FastAPI, SQLAlchemy ni de servicios externos.

| Módulo | Contenido |
|---|---|
| `users/` | Usuario, roles fijos, estados, tokens de cuenta, vigencias (verificación 24 h, recuperación 1 h, acceso 15 min, renovación 7 días), versión de la política de datos y reglas de ingreso. |
| `candidates/` | Hoja de vida (PDF o DOCX, máx. 5 MB), texto extraído y perfil profesional. |
| `vacancies/` | Vacante, requisitos y transiciones borrador → publicada → cerrada. |
| `job_applications/` | Postulación, estados (solo el reclutador los cambia) y vistas para candidato y reclutador. |
| `analysis/` | Análisis, niveles de coincidencia y datos que se envían a la IA. |
| `audit/` | Operaciones auditadas y formato del elemento afectado (`candidato:12`). |
| `errors.py` | Errores de dominio que la API traduce al formato único (código, mensaje y traza). |
