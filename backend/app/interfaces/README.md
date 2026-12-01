# Interfaces

| Carpeta | Contenido |
|---|---|
| `api/routers/` | Endpoints por módulo: `auth` (registro, verificación, sesión, recuperación), `usuarios` (administrador), `vacantes`, `candidatos` (hoja de vida y perfil), `postulaciones` y `auditoria`. |
| `api/schemas/` | Esquemas Pydantic de entrada y salida. |
| `api/seguridad.py` | Usuario actual a partir del JWT, `requerir_rol(...)` y `exigir_propietario(...)`. |
| `api/errors.py` | Formato único de errores, identificador de traza (`X-Traza-Id`) y logs sin datos personales. |
| `api/dependencies.py` | Arma cada caso de uso con su infraestructura según la configuración (`config.py`). |
| `api/tareas.py` | Análisis en segundo plano con BackgroundTasks. |
| `cli/` | Comandos: crear administrador, reintentar análisis, borrar inactivos y preparar despliegue. |

La documentación OpenAPI se genera en `/docs` al ejecutar la API.
