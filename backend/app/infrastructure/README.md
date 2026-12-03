# Infraestructura

Implementaciones de los puertos del dominio.

| Carpeta | Contenido |
|---|---|
| `database/` | Configuración de PostgreSQL (`config.py`, `session.py`), modelos SQLAlchemy (`models.py`) y repositorios por módulo. Las migraciones están en `backend/alembic/`. |
| `security/` | Hash Argon2, tokens de un solo uso (solo se guarda su SHA-256), JWT HS256 y límite de intentos en memoria. |
| `email/` | Brevo (`brevo.py`, recibe nombre y correo; en la decisión, también cargo y encuentro), consola para desarrollo y archivo para pruebas E2E. |
| `documents/` | Tipo real del archivo (`filetype`) y extracción de PDF y DOCX en memoria con detección de texto oculto (`extractor.py`). |
| `anonymization/` | Anonimizador por reglas: atributos protegidos antes de guardar y, además, contacto y nombre antes de la IA. |
| `ai/` | Cliente de Claude (`claude.py`: salida JSON estricta, validación con Pydantic, fallbacks de seguridad) y proveedor simulado para pruebas. |
| `reloj.py` | Hora actual en UTC (se reemplaza en las pruebas). |
