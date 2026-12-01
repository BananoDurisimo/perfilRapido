# TASKS.md — PerfilRápido

> **Etapa SDD:** planificación de tareas e implementación  
> **Propósito:** dividir el plan en tareas pequeñas, ordenadas y verificables.

| Campo | Valor |
|---|---|
| Proyecto | PerfilRápido |
| Versión | 1.2 |
| Responsable | Mariana López (Product Owner), Vicente Rios (Líder técnico), Felipe Echeverri (Responsable de datos y privacidad) |
| Fecha | 01-12-2026 |

## 1. Objetivo

Dividir `PLAN.md` 1.1 en tareas ordenadas y verificables para construir PerfilRápido: registro y postulación de candidatos, gestión de vacantes, análisis anonimizado con Claude y revisión humana por parte del reclutador, cumpliendo `CONSTITUTION.md` 1.2 y `PROJECT_SPEC.md` 1.2.

Responsables por rol: Vicente Rios (tareas técnicas), Felipe Echeverri (privacidad, anonimización y sesgo) y Mariana López (revisión, aceptación y entrega).

## 2. Reglas de ejecución

1. Leer `CONSTITUTION.md`, `PROJECT_SPEC.md` y `PLAN.md`.
2. Seguir el orden y las dependencias entre tareas.
3. Implementar una tarea verificable a la vez.
4. No agregar funcionalidades no especificadas.
5. Ejecutar y registrar las pruebas disponibles.
6. Marcar una tarea completa solo con evidencia.
7. Usar solo datos ficticios en pruebas y ejemplos.
8. Las tareas de **Tipo: Equipo** las resuelven personas, no la IA. Si la siguiente tarea pendiente depende de una tarea de equipo sin completar, la IA se detiene e informa qué falta.
9. Crear o modificar solo los archivos indicados en **Archivos afectados**; si hace falta otro, explicarlo antes.

**Prompt para implementar una tarea:**

```markdown
Lee CONSTITUTION.md, PROJECT_SPEC.md, PLAN.md y TASKS.md. Desarrolla únicamente la primera tarea de Tipo "Código" con estado "Pendiente" cuyas dependencias estén completadas. No avances a otra tarea. Al terminar, explica los archivos creados o modificados, relaciónalos con los requisitos, muestra la evidencia de las pruebas ejecutadas y actualiza el estado de la tarea en TASKS.md.
```

## 3. Estados

- **Pendiente:** aún no iniciada.
- **En progreso:** en desarrollo.
- **Bloqueada:** no puede continuar.
- **En revisión:** requiere validación.
- **Completada:** cumple el criterio y tiene evidencia.

## 4. Fase 1 — Preparación

### T01 — Resolver decisiones pendientes y aprobar dependencias

- **Tipo:** Equipo
- **Objetivo:** cerrar lo que `PLAN.md` dejó sin definir antes de escribir código.
- **Requisitos relacionados:** Constitución secciones 7 y 9; `PLAN.md` secciones 3 y 16
- **Archivos afectados:** `PLAN.md`, `PROJECT_SPEC.md`, `CONSTITUTION.md`
- **Dependencias:** Ninguna
- **Responsable:** Vicente Rios (aprueba Mariana López)
- **Estado:** En revisión (decisiones técnicas aprobadas; falta la aprobación de los documentos por el Product Owner y el Responsable de datos)

**Actividades:**

- [x] Aprobar las dependencias propuestas (pdfplumber, python-docx, argon2-cffi, PyJWT, anthropic, httpx; `filetype` en lugar de python-magic; SQLAlchemy, Alembic y psycopg). Líder técnico, 01-12-2026.
- [x] Definir el modelo de Claude (`claude-opus-5-5`), el proveedor de despliegue (Render) y el mecanismo de la tarea programada de borrado (flujo programado de GitHub Actions). Líder técnico, 01-12-2026.
- [x] Registrar la URL del repositorio: https://github.com/BananoDurisimo/perfilRapido (01-12-2026).
- [ ] Aprobar (Líder técnico: aprobado el 01-12-2026; pendiente Product Owner y Responsable de datos) `CONSTITUTION.md` 1.2, `PROJECT_SPEC.md` 1.2 y `PLAN.md` 1.2 (Brevo, roles fijos, atributos protegidos no guardados, `requiere_revision` y borrado por actividad). El RNF-01 de 2 segundos ya lo validó Mariana López (Product Owner) el 01-12-2026.

**Criterio de finalización:** `PLAN.md` sin decisiones pendientes y documentos actualizados con su versión.

**Evidencia:** commit `docs:` con los documentos actualizados.

### T02 — Repositorio y estructura inicial

- **Tipo:** Código
- **Objetivo:** crear el repositorio con la estructura de `PLAN.md`.
- **Requisitos relacionados:** RNF-04
- **Archivos afectados:** `frontend/`, `backend/`, `.env.example`, `.gitignore`, `README.md`
- **Dependencias:** T01
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #1 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear el repositorio con las ramas `main` y `develop` (Gitflow).
- [x] Crear el proyecto Next.js 15+ con TypeScript y Tailwind CSS (Next.js 16.4.6, Tailwind 4.3), y el proyecto FastAPI con Python 3.12+ (FastAPI 0.165, Uvicorn 0.55).
- [x] Crear las carpetas por módulo y capa definidas en `PLAN.md`.
- [x] Crear `.env.example` sin valores reales.

**Evidencia registrada (01-12-2026):** `next dev` responde `GET /` con 200; `uvicorn app.main:app` responde `/docs` y `/openapi.json` con 200; `tsc --noEmit` y `eslint` sin errores. Commits `chore:` en la rama `chore/estructura-inicial`.

**Criterio de finalización:** frontend y backend arrancan en local sin errores.

**Evidencia:** commit `chore:` y captura de ambos servicios en ejecución.

### T03 — Calidad e integración continua

- **Tipo:** Código
- **Objetivo:** automatizar estilo y pruebas en cada Pull Request.
- **Requisitos relacionados:** RNF-07; Constitución sección 8
- **Archivos afectados:** `.github/workflows/ci.yml`, `frontend/eslint.config.mjs`, `frontend/.prettierrc`, `backend/pyproject.toml`
- **Dependencias:** T02
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #2 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Configurar ESLint, Prettier y Ruff.
- [x] Configurar pytest, Vitest y React Testing Library con una prueba de ejemplo.
- [x] Crear el flujo de GitHub Actions: lint, pruebas y prueba de sesgo (vacía por ahora).
- [x] Proteger `main` y `develop` (2 y 1 aprobaciones, sin fusión con fallos). Los tres trabajos de la CI son checks obligatorios; el administrador puede saltar las reglas.

**Criterio de finalización:** un Pull Request de prueba ejecuta el flujo completo en verde.

**Evidencia:** enlace a la ejecución de GitHub Actions.

**Avance (01-12-2026):** en local pasan Ruff (lint y formato), pytest (1 prueba, 1 omitida: la de sesgo, vacía hasta T14), ESLint, Prettier, TypeScript, Vitest (1 prueba) y `next build`. El PR #2 ejecutó el flujo completo en verde: https://github.com/BananoDurisimo/perfilRapido/actions/runs/46729555573 (fusionado en `develop` por el administrador sin aprobación, por decisión del Líder técnico). En CI se agregó `next typegen` antes de `tsc` para generar los tipos de rutas de Next.js. Archivos adicionales a los indicados: `frontend/package.json` y `package-lock.json` (scripts y dependencias), `frontend/.prettierignore`, `frontend/vitest.config.mts`, `frontend/vitest.setup.ts`, `frontend/src/app/page.test.tsx`, `backend/tests/unit/test_app.py` y `backend/tests/bias/test_sesgo.py` (pruebas de ejemplo). `@types/node` pasa a `^24` para coincidir con Node 24.

### T04 — Base de datos y migración inicial

- **Tipo:** Código
- **Objetivo:** crear el esquema de datos del `PROJECT_SPEC.md`.
- **Requisitos relacionados:** RNF-06; `PROJECT_SPEC.md` sección 11
- **Archivos afectados:** `backend/app/infrastructure/database/`, `backend/alembic/`
- **Dependencias:** T02
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #4 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Configurar PostgreSQL 16+, SQLAlchemy 2 y Alembic.
- [x] Crear los modelos: Usuario, Rol, TokenCuenta, Candidato, Autorización, Vacante, Habilidad, HabilidadCandidato, RequisitoVacante, Postulación, Análisis y Auditoría, con los atributos de `PROJECT_SPEC.md` sección 11 (incluidos `requiere_revision`, `fecha_ultima_actividad` y `habilidades_detectadas`).
- [x] Agregar la restricción única de postulación por candidato y vacante.
- [x] Cargar los roles administrador, reclutador y candidato.

**Criterio de finalización:** `alembic upgrade head` crea el esquema completo en una base vacía.

**Evidencia:** salida de la migración y listado de tablas.

**Avance (01-12-2026):** modelos en `backend/app/infrastructure/database/models.py` y migración `backend/alembic/versions/0001_esquema_inicial.py` (12 tablas, estados como texto con restricción CHECK, roles fijos cargados). La CI levanta PostgreSQL 16, ejecuta `alembic upgrade head`, lista las tablas, ejecuta `alembic downgrade base` y corre `tests/integration/test_migraciones.py` (tablas, roles, `alembic check`, postulación única y estado inválido). Ejecución en verde con PostgreSQL 16 (12 tablas creadas, `downgrade` correcto, 10 pruebas aprobadas): https://github.com/BananoDurisimo/perfilRapido/actions/runs/46730568706 (PR #4, fusionado por el administrador). En local se verificó el SQL generado con `alembic upgrade head --sql` (no hay PostgreSQL instalado). Archivos adicionales: `backend/pyproject.toml` (dependencias, configuración de Alembic sin `alembic.ini` y de Ruff), `.github/workflows/ci.yml` (servicio PostgreSQL) y pruebas en `backend/tests/`.

### T05 — Formato único de errores y logs

- **Tipo:** Código
- **Objetivo:** responder todos los errores con código, mensaje e identificador de traza, sin datos personales.
- **Requisitos relacionados:** `PROJECT_SPEC.md` sección 18; Constitución sección 3
- **Archivos afectados:** `backend/app/interfaces/api/errors.py`, `backend/app/main.py`, `backend/tests/unit/`
- **Dependencias:** T02
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #5 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear el manejador global de errores de FastAPI.
- [x] Configurar logs sin datos personales.
- [x] Probar un error controlado y uno inesperado.

**Criterio de finalización:** ningún error expone trazas internas ni datos personales.

**Evidencia:** prueba de pytest y ejemplo de respuesta de error.

**Avance (01-12-2026):** `backend/tests/unit/test_errores.py` (9 pruebas) pasa en local. Cubre un error controlado (409), uno inesperado (500, cuyo mensaje trae un correo ficticio que no aparece ni en la respuesta ni en el log), uno de validación (422, indica el campo sin repetir el valor), una ruta inexistente (404) y el enmascarado de correos y números en los logs. Ejemplo de respuesta:

```json
{"error": {"codigo": "ERROR_INTERNO", "mensaje": "Ocurrió un error inesperado. Intente de nuevo más tarde.", "traza_id": "f56182ece9f941098b17b666a38338bd"}}
```

Cada respuesta lleva la cabecera `X-Traza-Id`. El middleware de traza responde los errores inesperados para que la excepción no llegue al servidor (Uvicorn escribiría la traza completa con el mensaje en su log).

## 5. Fase 2 — Desarrollo del núcleo

### T06 — Registro de candidatos, autorización y verificación de correo

- **Tipo:** Código
- **Objetivo:** permitir que el candidato cree su cuenta con autorización y la verifique por correo.
- **Módulo:** Autenticación y usuarios
- **Requisitos relacionados:** RF-01, RF-02, RNF-02
- **Archivos afectados:** `backend/app/domain/users/`, `backend/app/application/users/`, `backend/app/infrastructure/email/`, `backend/app/infrastructure/security/`, `backend/app/interfaces/api/`
- **Dependencias:** T04, T05
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #6 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Implementar el caso de uso de registro con hash Argon2 y registro de fecha y versión de la política.
- [x] Generar tokens de un solo uso con vencimiento, guardados como hash.
- [x] Implementar el cliente de Brevo detrás de una interfaz de envío de correo.
- [x] Implementar verificación y reenvío del enlace.
- [x] Probar CP-01, CP-02 y CP-03.

**Criterio de finalización:** sin aceptar la política no se crea la cuenta, y la cuenta solo se activa con el enlace válido.

**Evidencia:** reporte de pytest con CP-01 a CP-03.

**Evidencia registrada (01-12-2026):** CI en verde con PostgreSQL (42 pruebas aprobadas, ninguna omitida): https://github.com/BananoDurisimo/perfilRapido/actions/runs/46732616596 (PR #6, fusionado por el administrador).

**Detalle:** endpoints `POST /auth/registro`, `/auth/verificar-correo` y `/auth/reenviar-verificacion`. Pruebas unitarias (`tests/unit/test_registro.py`, `test_brevo.py`) con dobles en memoria, y de integración contra PostgreSQL en la CI (`tests/integration/test_api_registro.py`). CP-03 se prueba aquí con la regla de dominio `Usuario.puede_ingresar()` (cuenta sin verificar → no ingresa); el endpoint de inicio de sesión que la aplica llega en T07. Archivos adicionales: `app/domain/errors.py` (errores de dominio compartidos), `app/infrastructure/database/repositorio_usuarios.py`, `app/infrastructure/reloj.py`, `.env.example` (`BREVO_REMITENTE`, `FRONTEND_URL`) y `backend/pyproject.toml` (argon2-cffi y httpx). Los estados de usuario y token pasan de `models.py` al dominio.

### T07 — Inicio de sesión, JWT y límite de intentos

- **Tipo:** Código
- **Objetivo:** autenticar por rol con tokens seguros.
- **Módulo:** Autenticación y usuarios
- **Requisitos relacionados:** RF-03, RNF-02
- **Archivos afectados:** `backend/app/application/users/`, `backend/app/infrastructure/security/`, `backend/app/interfaces/api/`
- **Dependencias:** T06
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #7 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Emitir token de acceso de 15 minutos y de renovación de 7 días con revocación.
- [x] Bloquear el ingreso de candidatos sin correo verificado.
- [x] Actualizar `fecha_ultima_actividad` del candidato al iniciar sesión.
- [x] Implementar el límite de intentos de inicio de sesión y registro.
- [x] Crear las dependencias de seguridad por rol y por propietario del recurso.
- [x] Probar CP-04.

**Criterio de finalización:** cada rol ingresa solo a sus endpoints y un candidato no accede a recursos de otro.

**Evidencia:** reporte de pytest con CP-04 y pruebas de acceso por rol.

**Avance (01-12-2026):** endpoints `POST /auth/login`, `/auth/renovar`, `/auth/cerrar-sesion` y `GET /auth/yo`. Token de acceso JWT HS256 de 15 minutos; token de renovación aleatorio de 7 días guardado como hash en `token_cuenta` (tipo `renovacion_sesion`, migración `0002`), rotado en cada uso y con revocación de todas las sesiones si se reutiliza uno rotado. Límite de intentos en memoria: 5 fallos por correo y 20 por IP cada 15 minutos; 5 registros o reenvíos por IP cada hora; responde 429 con `Retry-After`. Dependencias `obtener_usuario_actual`, `requerir_rol` y `exigir_propietario` en `app/interfaces/api/seguridad.py`. Pruebas: `tests/unit/test_sesion.py` y `test_seguridad.py` (59 unitarias en local) y `tests/integration/test_api_sesion.py` (CP-03 y CP-04 en la API, rotación, cierre y límites) en la CI. Limitación: el límite de intentos vive en la memoria del proceso (una sola instancia). Archivos adicionales: `app/domain/errors.py`, `app/domain/users/`, `app/infrastructure/database/repositorio_usuarios.py`, `backend/alembic/versions/0002_token_renovacion.py`, `backend/pyproject.toml` (PyJWT y `pythonpath` de pytest) y `backend/tests/dobles.py`.

**Evidencia registrada:** CI en verde con PostgreSQL (77 pruebas, ninguna omitida): https://github.com/BananoDurisimo/perfilRapido/actions/runs/46733750404 (PR #7).

### T08 — Recuperación de contraseña

- **Tipo:** Código
- **Objetivo:** restablecer la contraseña por correo.
- **Módulo:** Autenticación y usuarios
- **Requisitos relacionados:** RF-04
- **Archivos afectados:** `backend/app/application/users/`, `backend/app/interfaces/api/`
- **Dependencias:** T06, T07
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #8 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Implementar solicitud y restablecimiento con enlace de un solo uso.
- [x] Responder igual exista o no el correo.
- [x] Aplicar el límite de intentos.
- [x] Probar CP-05.

**Criterio de finalización:** la contraseña cambia con un enlace válido y el enlace no se puede reutilizar.

**Evidencia:** reporte de pytest con CP-05.

**Avance (01-12-2026):** `POST /auth/recuperar-contrasena` (misma respuesta exista o no el correo, y aunque falle el envío) y `POST /auth/restablecer-contrasena`. Enlace de un solo uso que vence en 1 hora; una nueva solicitud invalida el anterior; al restablecer se cierran todas las sesiones del usuario. Límite: 5 solicitudes por IP por hora y 10 restablecimientos fallidos por IP por hora. Pruebas: `tests/unit/test_recuperacion.py` (9) y CP-05 en la API contra PostgreSQL (`tests/integration/test_api_sesion.py`). Archivos adicionales: puertos y repositorio de usuarios, plantillas de correo (Brevo y consola) y dobles de prueba.

**Evidencia registrada:** CI en verde con PostgreSQL (87 pruebas, ninguna omitida): https://github.com/BananoDurisimo/perfilRapido/actions/runs/46734449225 (PR #8).

### T09 — Administración de usuarios y roles

- **Tipo:** Código
- **Objetivo:** permitir al administrador gestionar usuarios internos y cuentas.
- **Módulo:** Autenticación y usuarios
- **Requisitos relacionados:** RF-05
- **Archivos afectados:** `backend/app/application/users/`, `backend/app/interfaces/api/`
- **Dependencias:** T07
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #9 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear, modificar y desactivar administradores y reclutadores, y asignarles uno de los roles fijos.
- [x] Desactivar cuentas de candidatos.
- [x] Probar que solo el administrador accede a estos endpoints.

**Criterio de finalización:** un administrador crea un reclutador que puede iniciar sesión con su rol.

**Evidencia:** reporte de pytest.

**Avance (01-12-2026):** endpoints de administrador `GET/POST /admin/usuarios`, `PATCH /admin/usuarios/{id}`, `POST /admin/usuarios/{id}/desactivar` y `/reactivar`, protegidos con `requerir_rol(administrador)`. Solo se crean y modifican administradores y reclutadores; las cuentas de candidato solo se desactivan o reactivan. Un administrador no puede desactivarse ni quitarse su rol. Desactivar o cambiar la contraseña cierra las sesiones. Comando `python -m app.interfaces.cli.crear_administrador` para el primer administrador (contraseña por teclado o `ADMIN_CONTRASENA`). Pruebas: `tests/unit/test_administracion.py` (12) y `tests/integration/test_api_admin.py` (reclutador creado que ingresa con su rol, acceso solo de administrador, desactivación, comando). Archivos adicionales: puertos y repositorio de usuarios, `app/interfaces/cli/` y `tests/integration/conftest.py`.

### T10 — Gestión y consulta de vacantes

- **Tipo:** Código
- **Objetivo:** crear, publicar y cerrar vacantes, y mostrar las publicadas a los candidatos.
- **Módulo:** Vacantes
- **Requisitos relacionados:** RF-06, RF-07
- **Archivos afectados:** `backend/app/domain/vacancies/`, `backend/app/application/vacancies/`, `backend/app/interfaces/api/`
- **Dependencias:** T07
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #10 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Implementar el CRUD de vacantes y requisitos con estados borrador, publicada y cerrada.
- [x] Implementar el listado y la búsqueda por palabra clave solo de vacantes publicadas.
- [x] Probar CP-06.

**Criterio de finalización:** los candidatos solo ven vacantes publicadas.

**Evidencia:** reporte de pytest con CP-06.

**Avance (01-12-2026):** módulo de vacantes con Clean Architecture (`app/domain/vacancies/`, `app/application/vacancies/gestion.py`, `app/infrastructure/database/repositorio_vacantes.py`). Reclutador (`/reclutador/vacantes`): crear (borrador), listar las suyas, ver, modificar (si no está cerrada), publicar (desde borrador o cerrada), cerrar (si está publicada) y eliminar (solo borradores, para no perder postulaciones). Un reclutador no ve ni gestiona vacantes de otro (404). Candidatos y demás usuarios con sesión (`/vacantes`): listado y búsqueda por palabra clave en cargo, descripción, formación, experiencia y habilidades, solo de vacantes publicadas; el detalle de una no publicada responde 404. Las habilidades se normalizan (minúsculas, sin repetidos) y forman un catálogo compartido. Pruebas: `tests/unit/test_vacantes.py` (9) y `tests/integration/test_api_vacantes.py` (CP-06, búsqueda, cierre, modificación, permisos). Archivos adicionales: `models.py` (relaciones de requisitos; el estado de la vacante pasa al dominio) y `app/main.py`.

### T11 — Carga y validación de hojas de vida

- **Tipo:** Código
- **Objetivo:** recibir la hoja de vida del candidato y rechazar archivos inválidos.
- **Módulo:** Candidatos
- **Requisitos relacionados:** RF-08
- **Archivos afectados:** `backend/app/application/candidates/`, `backend/app/infrastructure/documents/`, `backend/app/interfaces/api/`
- **Dependencias:** T07
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #11 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Validar el tipo real del archivo (PDF o DOCX), no solo la extensión.
- [x] Rechazar archivos mayores a 5 MB.
- [x] Mantener el archivo solo en memoria temporal.
- [x] Probar CP-07.

**Criterio de finalización:** archivos con formato no permitido, renombrados o mayores a 5 MB se rechazan con el mensaje correcto.

**Evidencia:** reporte de pytest con CP-07.

**Avance (01-12-2026):** `PUT /candidato/hoja-de-vida` (solo candidatos). El archivo llega como cuerpo binario con el nombre en la cabecera `X-Nombre-Archivo`, para no agregar `python-multipart` (dependencia no aprobada en T01). Se lee por partes y se corta al pasar de 5 MB, sin cargarlo entero; nunca se escribe en disco. El tipo real se detecta por la firma del contenido con `filetype` (PDF o DOCX) y la extensión debe coincidir, así que un ejecutable o un DOCX renombrado como PDF se rechazan. Pruebas: `tests/unit/test_carga_hoja_de_vida.py` (12, CP-07). La extracción del contenido llega en T12. Archivos adicionales: `app/domain/candidates/` y `backend/pyproject.toml` (`filetype`).

### T12 — Extracción de información y detección de texto oculto

- **Tipo:** Código
- **Objetivo:** estructurar la información profesional y eliminar el archivo original.
- **Módulo:** Candidatos
- **Requisitos relacionados:** RF-09, RN-11; Constitución 5.1, 5.2 y 6
- **Archivos afectados:** `backend/app/infrastructure/documents/`, `backend/app/application/candidates/`, `backend/tests/`
- **Dependencias:** T11, T14 (las reglas del anonimizador filtran el perfil antes de guardarlo)
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #13 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Extraer texto con pdfplumber y python-docx.
- [x] Estructurar formación, experiencia, certificaciones y habilidades.
- [x] Detectar texto oculto o en blanco, excluirlo y activar `requiere_revision`.
- [x] Eliminar los atributos protegidos con las reglas del anonimizador antes de guardar el perfil.
- [x] Eliminar el archivo original tras la extracción.
- [x] Probar CP-08 y CP-15 con hojas de vida ficticias.

**Criterio de finalización:** la información queda estructurada sin atributos protegidos, el texto oculto se marca y ningún archivo original queda guardado.

**Evidencia:** reporte de pytest con CP-08 y CP-15.

**Avance (01-12-2026):** `PUT /candidato/hoja-de-vida` ahora procesa la hoja de vida y devuelve el perfil; `GET /candidato/perfil` lo consulta. Flujo (`app/application/candidates/perfil.py`): validación (T11) → extracción en memoria con pdfplumber y python-docx (`app/infrastructure/documents/extractor.py`) → exclusión de texto oculto o en blanco (PDF: blanco, menor a 2 pt o fuera de la página; DOCX: oculto, blanco o menor a 2 pt) → exclusión de líneas que dan órdenes a la IA (Constitución 5.2) → estructuración por títulos en formación, experiencia, certificaciones y habilidades, más teléfono y habilidades del catálogo mencionadas (`estructuracion.py`; las secciones de datos personales y referencias se descartan) → filtro de atributos protegidos del anonimizador (T14) **antes de guardar** → guardado con `requiere_revision` si hubo texto oculto o instrucciones. El archivo nunca se escribe en disco ni en la base. Migración `0003`: columnas `certificaciones` y `fecha_carga_hoja_de_vida` en `candidato` (RF-09 incluye certificaciones; la fecha indica que la hoja de vida está procesada, RN-05). Pruebas: `tests/unit/test_extraccion.py` (23: CP-08, CP-15 en PDF y DOCX, instrucciones visibles, archivo dañado, sin escritura en disco) y `tests/integration/test_api_candidatos.py` (flujo completo contra PostgreSQL, ninguna columna binaria). Archivos adicionales: `models.py`, `repositorio_candidatos.py`, `tests/fixtures/documentos.py` (PDF y DOCX ficticios generados en memoria) y `pyproject.toml` (pdfplumber y python-docx).

### T13 — Gestión del perfil del candidato

- **Tipo:** Código
- **Objetivo:** permitir al candidato corregir su perfil y eliminar su cuenta.
- **Módulo:** Candidatos
- **Requisitos relacionados:** RF-10, RF-16
- **Archivos afectados:** `backend/app/application/candidates/`, `backend/app/interfaces/api/`
- **Dependencias:** T12
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #14 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Implementar consulta y corrección de los datos extraídos (actualiza `fecha_ultima_actividad`).
- [x] Implementar la eliminación de la cuenta con borrado de todos los datos del candidato.
- [x] Probar CP-13.

**Criterio de finalización:** al eliminar la cuenta no quedan datos del candidato, salvo el registro de auditoría.

**Evidencia:** reporte de pytest con CP-13.

**Avance (01-12-2026):** `GET /candidato/perfil`, `PUT /candidato/perfil` (corrección) y `POST /candidato/cuenta/eliminar`. La corrección pasa por el mismo filtro que la hoja de vida (sin atributos protegidos ni instrucciones para la IA), normaliza las habilidades, actualiza `fecha_ultima_actividad` y no quita la marca `requiere_revision`. La eliminación pide la contraseña actual, borra el usuario y en cascada perfil, autorización, habilidades, tokens, postulaciones y análisis, y deja un registro de auditoría sin usuario ni datos personales (`candidato:<id>`, operación `eliminacion`). Se agrega el registro mínimo de auditoría (`app/domain/audit/`, `repositorio_auditoria.py`) que T18 amplía; las modificaciones del perfil también se auditan. Pruebas: `tests/unit/test_perfil.py` (5) y `tests/integration/test_api_candidatos.py` (corrección y CP-13: no queda ninguna fila del candidato salvo la auditoría y la sesión deja de servir).

### T14 — Anonimizador

- **Tipo:** Código
- **Objetivo:** eliminar datos de contacto y atributos protegidos antes de enviar el perfil a Claude.
- **Módulo:** Análisis de perfiles
- **Requisitos relacionados:** RF-13, RNF-06; Constitución 5.1 y 6
- **Archivos afectados:** `backend/app/infrastructure/anonymization/`, `backend/tests/fixtures/`, `backend/tests/unit/`
- **Dependencias:** T03 (trabaja sobre texto con datos ficticios; debe completarse antes de T12)
- **Responsable:** Felipe Echeverri
- **Estado:** Completada (PR #12 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Definir las reglas y expresiones regulares para contacto y cada atributo protegido de la Constitución.
- [x] Crear un conjunto de hojas de vida ficticias con esos datos.
- [x] Implementar el anonimizador.
- [x] Probar CP-11.

**Criterio de finalización:** ningún dato de contacto ni atributo protegido del conjunto de prueba aparece en el texto anonimizado.

**Evidencia:** reporte de pytest con CP-11.

**Avance (01-12-2026):** `app/infrastructure/anonymization/anonimizador.py`, determinista, por reglas y expresiones regulares insensibles a tildes. `filtrar_atributos_protegidos` (antes de guardar el perfil) quita campos con etiqueta ("Edad:", "Estado civil:", "Dirección:"…) y frases de texto libre de cada atributo protegido de la Constitución 5.1 (edad, nacimiento, estado civil, género, orientación sexual, origen étnico y color de piel, religión, embarazo, discapacidad, nacionalidad en contexto, opinión política, fotografía, dirección y residencia, maternidad o paternidad). `anonimizar_para_ia` además quita correo, teléfonos, enlaces, documento de identidad y el nombre del candidato. No toca texto profesional parecido ("5 años de experiencia", "ASP.NET", "2018-2021", "Escuela Colombiana de…"). Hojas de vida ficticias en `tests/fixtures/hojas_de_vida.py`. Pruebas: `tests/unit/test_anonimizador.py` (CP-11) y `tests/bias/test_sesgo.py` (16 pares que solo cambian un atributo protegido producen el mismo texto; ya corre en la CI). Limitación: no detecta el género implícito en la forma de una palabra ("ingeniera"/"ingeniero").

### T15 — Postulaciones

- **Tipo:** Código
- **Objetivo:** registrar postulaciones y gestionar su estado.
- **Módulo:** Postulaciones
- **Requisitos relacionados:** RF-11, RF-12, RF-15
- **Archivos afectados:** `backend/app/domain/job_applications/`, `backend/app/application/job_applications/`, `backend/app/interfaces/api/`
- **Dependencias:** T10, T12
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #15 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Validar hoja de vida procesada, vacante publicada y postulación única.
- [x] Actualizar `fecha_ultima_actividad` del candidato al postularse.
- [x] Listar las postulaciones del candidato sin análisis.
- [x] Permitir solo al reclutador cambiar el estado.
- [x] Probar CP-09, CP-10 y CP-12.

**Criterio de finalización:** no hay postulaciones duplicadas y solo el reclutador cambia estados.

**Evidencia:** reporte de pytest con CP-09, CP-10 y CP-12.

**Avance (01-12-2026):** módulo de postulaciones (`app/domain/job_applications/`, `app/application/job_applications/postulaciones.py`, `repositorio_postulaciones.py`). Candidato: `POST /candidato/postulaciones` (exige hoja de vida procesada y vacante publicada; postulación única también ante peticiones simultáneas; actualiza `fecha_ultima_actividad`), `GET /candidato/postulaciones` y `GET /candidato/postulaciones/{id}` (vacante, fecha y estado, sin análisis; una ajena responde 403). Reclutador: `GET /reclutador/vacantes/{id}/postulaciones?estado=` y `PUT /reclutador/postulaciones/{id}/estado`, solo sobre sus vacantes; un candidato recibe 403. La creación, la consulta del reclutador y cada cambio de estado quedan en auditoría. Pruebas: `tests/unit/test_postulaciones.py` (7) y `tests/integration/test_api_postulaciones.py` (CP-09, CP-10, CP-12, sin hoja de vida, listado, filtro y auditoría). El estado de la postulación pasa de `models.py` al dominio.

### T16 — Cliente de Claude y análisis de la postulación

- **Tipo:** Código
- **Objetivo:** analizar el perfil anonimizado frente a la vacante y clasificar la coincidencia.
- **Módulo:** Análisis de perfiles
- **Requisitos relacionados:** RF-13, RF-14
- **Archivos afectados:** `backend/app/infrastructure/ai/`, `backend/app/application/analysis/`, `backend/app/domain/analysis/`
- **Dependencias:** T14, T15
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #16 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Implementar el cliente de Claude detrás de una interfaz.
- [x] Enviar el perfil anonimizado delimitado como datos y pedir la respuesta en JSON.
- [x] Validar la respuesta con Pydantic y guardar nivel, resumen, habilidades detectadas y explicación.
- [x] Probar con Claude simulado, incluida una respuesta con formato inválido.

**Criterio de finalización:** con Claude simulado se guarda un análisis válido, y una respuesta inválida deja el análisis con error.

**Evidencia:** reporte de pytest.

**Avance (01-12-2026):** módulo de análisis (`app/domain/analysis/`, `app/application/analysis/`, `app/infrastructure/ai/claude.py`, `repositorio_analisis.py`). El mensaje (`mensaje.py`, función pura) arma el perfil con formación, experiencia, certificaciones y habilidades, lo anonimiza con el nombre del candidato (T14) y lo envía delimitado entre `<perfil>` y `<vacante>`; el contenido no puede abrir ni cerrar etiquetas. El cliente de Claude usa `claude-opus-5-5` (configurable con `MODELO_CLAUDE`), un sistema que declara el contenido como datos y prohíbe usar atributos protegidos, salida JSON con esquema estricto (`output_config.format`), esfuerzo `medium` y `fallbacks: "default"` (beta) para que un rechazo de seguridad se reintente en otro modelo. La respuesta se valida con Pydantic; rechazo, respuesta cortada, JSON inválido o error de la API dejan el análisis en `error` (reintentable) y el motivo va al log sin datos personales. Sin `ANTHROPIC_API_KEY` el análisis queda con error hasta configurarla. Pruebas con Claude simulado: `tests/unit/test_analisis.py` (15) y una de integración con PostgreSQL que guarda el análisis completado y uno con error. Archivos adicionales: `models.py` (estados al dominio), `config.py`, `dependencies.py`, `.env.example` (`MODELO_CLAUDE`) y `pyproject.toml` (`anthropic`).

### T17 — Ejecución del análisis en segundo plano

- **Tipo:** Código
- **Objetivo:** ejecutar el análisis sin bloquear la API y permitir reintentos.
- **Módulo:** Análisis de perfiles
- **Requisitos relacionados:** RF-15, RNF-01
- **Archivos afectados:** `backend/app/application/analysis/`, `backend/app/interfaces/api/`
- **Dependencias:** T16
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #17 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Programar el análisis con BackgroundTasks al crear una postulación.
- [x] Manejar los estados pendiente, en procesamiento, completado y con error.
- [x] Implementar el reintento de análisis con error o pendientes.
- [x] Probar que la respuesta de la postulación no espera al análisis y llega en menos de 2 segundos (CP-16).

**Criterio de finalización:** cada postulación termina con un análisis completado o con error reintentable, sin bloquear la API.

**Evidencia:** reporte de pytest de integración.

**Avance (01-12-2026):** al crear una postulación se crea su análisis `pendiente` y se programa con `BackgroundTasks` (`app/interfaces/api/tareas.py`, con su propia sesión de base de datos); la respuesta no espera a Claude. Estados pendiente → en procesamiento → completado o error. Reintentos: `POST /reclutador/postulaciones/{id}/analisis/reintentar` (solo pendiente o con error; si no, 409) y el comando `python -m app.interfaces.cli.reintentar_analisis` para los que quedaron pendientes si el servidor se reinició (riesgo de PLAN.md 13). Para el reclutador: `GET /reclutador/postulaciones/{id}` con perfil, contacto, marca de revisión y análisis (consulta auditada) y el listado con estado y nivel del análisis. Pruebas: `tests/integration/test_analisis_segundo_plano.py` contra PostgreSQL: análisis completado y revisado, reintento tras error, y CP-16 con un servidor Uvicorn real y Claude simulado que tarda 3 s (la postulación responde en menos de 2 s y el análisis se completa después).

### T18 — Auditoría y borrado por inactividad

- **Tipo:** Código
- **Objetivo:** registrar operaciones sobre datos de candidatos y borrar cuentas inactivas.
- **Módulo:** Auditoría
- **Requisitos relacionados:** RF-16, RF-17, RNF-06
- **Archivos afectados:** `backend/app/application/audit/`, `backend/app/infrastructure/database/`, `backend/app/interfaces/api/`
- **Dependencias:** T13, T15, T01 (mecanismo de la tarea programada)
- **Responsable:** Felipe Echeverri
- **Estado:** Completada (PR #18 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Registrar consultas, creaciones, modificaciones y eliminaciones.
- [x] Implementar el borrado de candidatos con `fecha_ultima_actividad` mayor a 12 meses y su registro.
- [x] Probar CP-14.

**Criterio de finalización:** cada operación sobre datos de candidatos genera su registro de auditoría.

**Evidencia:** reporte de pytest con CP-14.

**Avance (01-12-2026):** auditoría de consultas, creaciones, modificaciones y eliminaciones sobre datos de candidatos: registro de la cuenta, consulta y corrección del propio perfil, carga de hoja de vida, eliminación de la cuenta, postulación, consulta del perfil por el reclutador (CP-14), cambios de estado, y creación, modificación, desactivación y reactivación por el administrador. Cada registro guarda usuario, operación, fecha y elemento (`candidato:12`), sin datos personales. `GET /admin/auditoria` (solo administrador) con filtros por operación, elemento, usuario y fechas, y paginación. Borrado por inactividad (`app/application/audit/borrado_inactividad.py`): candidatos con `fecha_ultima_actividad` de más de 12 meses (365 días), con registro `eliminacion_por_inactividad`; comando `python -m app.interfaces.cli.borrar_inactivos` y flujo programado diario `.github/workflows/borrado-inactividad.yml` (mecanismo de T01; sin el secreto `DATABASE_URL` no hace nada). Pruebas: `tests/unit/test_borrado_inactividad.py` y `tests/integration/test_auditoria.py` (CP-14, auditoría del registro, borrado de un candidato con 13 meses de inactividad y acceso solo del administrador).

## 6. Fase 3 — Interfaz e integración

### T19 — Base del frontend y sesión segura

- **Tipo:** Código
- **Objetivo:** conectar Next.js con la API sin exponer los tokens al navegador.
- **Requisitos relacionados:** RNF-02, RNF-04
- **Archivos afectados:** `frontend/src/app/api/`, `frontend/src/lib/`, `frontend/src/app/layout.tsx`, `frontend/src/proxy.ts` (en Next.js 16, `middleware.ts` pasó a llamarse `proxy.ts`)
- **Dependencias:** T07
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #19 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear los route handlers que guardan el JWT en cookies `httpOnly`, `Secure` y `SameSite=Strict`.
- [x] Crear el cliente de la API y los esquemas Zod compartidos.
- [x] Crear los layouts y la protección de rutas por rol.

**Criterio de finalización:** el token no es accesible desde JavaScript del navegador y cada rol solo abre sus rutas.

**Evidencia:** prueba de Vitest y revisión de cookies en el navegador.

**Avance (01-12-2026):** route handlers `/api/auth/login` y `/api/auth/logout` guardan y borran los tokens en cookies `httpOnly`, `Secure` y `SameSite=Strict` (`src/lib/sesion.ts`); al navegador solo le devuelven el rol y el nombre. El puente `/api/backend/[...ruta]` reenvía cada petición a la API con el token de la cookie, renueva la sesión una vez si el token venció (rotación de T07) y bloquea las rutas que devuelven tokens (`auth/login`, `auth/renovar`, `auth/cerrar-sesion`). Las peticiones que cambian datos desde otro origen se rechazan (CSRF, `src/lib/csrf.ts`). Cliente del navegador `src/lib/api.ts` (errores con el formato único de la API) y esquemas Zod compartidos `src/lib/esquemas.ts`. `src/proxy.ts` (reemplaza a `middleware.ts` en Next.js 16): sin sesión redirige a /login recordando la ruta; cada rol solo abre sus rutas (candidato: /vacantes, /perfil, /postulaciones; reclutador: /reclutador; administrador: /admin). Layouts con navegación por rol. Pruebas: `src/lib/sesion.test.ts` (14: cookies seguras y sin tokens en el cuerpo, CSRF, rutas bloqueadas, renovación, protección por rol y redirecciones abiertas). Archivos adicionales: `vitest.config.mts` (alias `@/`), `package.json` (zod) y `src/components/Encabezado.tsx`. Nota: las rutas del reclutador van bajo `/reclutador/...` (no `(recruiter)/postulaciones`), porque `/postulaciones` ya es del candidato y dos grupos no pueden resolver a la misma URL.

### T20 — Pantallas de acceso

- **Tipo:** Código
- **Objetivo:** implementar inicio de sesión, registro, verificación y recuperación.
- **Requisitos relacionados:** RF-01 a RF-04
- **Archivos afectados:** `frontend/src/app/(auth)/`, `frontend/src/features/auth/`
- **Dependencias:** T06, T08, T19
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #20 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear los formularios con validación Zod y la casilla de la política con enlace.
- [x] Mostrar errores comprensibles según `PROJECT_SPEC.md` sección 18.
- [x] Probar el recorrido con React Testing Library.

**Criterio de finalización:** un candidato se registra, verifica y entra desde la interfaz.

**Evidencia:** pruebas de componentes y captura del recorrido.

**Avance (01-12-2026):** pantallas `/login`, `/registro`, `/verificar-correo`, `/recuperar` y `/restablecer-contrasena` (`src/features/auth/components/`), con validación Zod, etiquetas en todos los campos, errores asociados a cada campo y avisos con texto (no solo color). El registro solo pide nombre, correo y contraseña, y la casilla de autorización enlaza a `/politica-de-datos` (versión 1.0, resume la Constitución 6; el texto definitivo lo aprueba el Responsable de datos). Errores de la sección 18: credenciales inválidas, correo sin verificar (con enlace para reenviar), demasiados intentos, enlace vencido o usado (con opción de pedir otro). Tras ingresar, cada rol va a su inicio o a la ruta que pidió si es suya. Página de inicio con acceso a registro e inicio de sesión. Pruebas: `src/features/auth/auth.test.tsx` (10: CP-01, CP-02, CP-03 y CP-04 en la interfaz, redirección por rol, verificación válida y vencida). Archivos adicionales: `src/components/ui.tsx` (campos, botones y avisos accesibles), `src/app/page.tsx`, `src/app/politica-de-datos/page.tsx` y `vitest.setup.ts` (limpieza del DOM entre pruebas). Falta la captura del recorrido completo con la API (T26).

### T21 — Portal del candidato: vacantes y postulación

- **Tipo:** Código
- **Objetivo:** permitir al candidato buscar vacantes publicadas y postularse.
- **Requisitos relacionados:** RF-07, RF-11
- **Archivos afectados:** `frontend/src/app/(candidate)/vacantes/`, `frontend/src/features/vacancies/`, `frontend/src/features/job-applications/`
- **Dependencias:** T10, T15, T19
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #21 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear el buscador por palabra clave y el listado de vacantes publicadas.
- [x] Crear el detalle de la vacante con botón de postulación.
- [x] Mostrar los errores de postulación duplicada, sin hoja de vida o vacante no disponible.

**Criterio de finalización:** el candidato encuentra una vacante publicada y se postula desde la interfaz.

**Evidencia:** pruebas de componentes y capturas.

**Avance (01-12-2026):** `/vacantes` (`BuscadorVacantes`): listado de vacantes publicadas y búsqueda por palabra clave. `/vacantes/[id]` (`DetalleVacante`): cargo, descripción, formación, experiencia y habilidades requeridas, con el botón `BotonPostulacion`. Errores de postulación duplicada (con enlace a mis postulaciones), sin hoja de vida (con enlace a cargarla) y vacante no disponible. Pruebas: `src/features/vacancies/vacantes-candidato.test.tsx` (5: listado, búsqueda, postulación, CP-09, sin hoja de vida y vacante cerrada). Ajuste en `Encabezado.tsx`: la lectura de la ruta actual va dentro de `Suspense` (requisito de Cache Components en rutas dinámicas) y se marca como activo el enlace más específico.

### T22 — Portal del candidato: mi perfil y mis postulaciones

- **Tipo:** Código
- **Objetivo:** permitir al candidato gestionar su hoja de vida y ver el estado de sus postulaciones.
- **Requisitos relacionados:** RF-08, RF-10, RF-12
- **Archivos afectados:** `frontend/src/app/(candidate)/perfil/`, `frontend/src/app/(candidate)/postulaciones/`, `frontend/src/features/candidates/`, `frontend/src/features/job-applications/`
- **Dependencias:** T13, T15, T19
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #22 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear la carga de hoja de vida con aviso de formato y tamaño.
- [x] Crear la edición de los datos extraídos y la eliminación de la cuenta.
- [x] Mostrar las postulaciones con vacante, fecha y estado, sin análisis.

**Criterio de finalización:** el candidato gestiona su perfil y ve sus postulaciones sin acceso al análisis.

**Evidencia:** pruebas de componentes y capturas.

**Avance (01-12-2026):** `/perfil` (`MiPerfil`): carga de hoja de vida con aviso de formato (PDF o DOCX) y tamaño (5 MB) validados antes de enviar, envío binario con el nombre en `X-Nombre-Archivo` (T11); edición de teléfono, formación, experiencia, certificaciones y habilidades; aviso cuando el perfil quedó marcado para revisión; eliminación de la cuenta con contraseña y casilla de confirmación, que luego cierra la sesión. `/postulaciones` (`MisPostulaciones`): vacante, fecha y estado, sin análisis ni nivel de coincidencia. Pruebas: `src/features/candidates/perfil-candidato.test.tsx` (6: CP-07 en la interfaz, envío del archivo, edición, eliminación con confirmación y RF-12 sin análisis).

### T23 — Panel del reclutador: dashboard y vacantes

- **Tipo:** Código
- **Objetivo:** permitir al reclutador gestionar sus vacantes.
- **Requisitos relacionados:** RF-06
- **Archivos afectados:** `frontend/src/app/(recruiter)/`, `frontend/src/features/vacancies/`
- **Dependencias:** T10, T19
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #23 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear el dashboard con resumen de vacantes, postulaciones y análisis.
- [x] Crear el formulario de vacante con requisitos y las acciones de publicar y cerrar.

**Criterio de finalización:** el reclutador crea y publica una vacante desde la interfaz.

**Evidencia:** pruebas de componentes y capturas.

**Avance (01-12-2026):** `/reclutador` (`DashboardReclutador`): total de vacantes por estado, postulaciones por estado, análisis por nivel, pendientes, con error y perfiles para revisar. Para no consultar las postulaciones de cada vacante (cada consulta queda auditada), se agregó al backend `GET /reclutador/resumen`, que solo devuelve conteos de las vacantes del reclutador. `/reclutador/vacantes` (`VacantesReclutador`): listado con filtro por estado y acciones publicar, cerrar, volver a publicar y eliminar borrador (con confirmación). `/reclutador/vacantes/nueva` y `/reclutador/vacantes/[id]` (`FormularioVacante`, `EditorVacante`): cargo, descripción, formación, experiencia y habilidades requeridas con nivel opcional; una vacante cerrada no se edita. Pruebas: `src/features/vacancies/panel-reclutador.test.tsx` (5) y `test_resumen_del_reclutador` en `backend/tests/integration/test_analisis_segundo_plano.py`. Archivos adicionales del backend: `app/domain/job_applications/` (`ResumenReclutador`), `repositorio_postulaciones.py`, `postulaciones.py` (servicio y router).

### T24 — Panel del reclutador: postulaciones y análisis

- **Tipo:** Código
- **Objetivo:** permitir al reclutador revisar postulaciones y decidir.
- **Requisitos relacionados:** RF-14, RF-15
- **Archivos afectados:** `frontend/src/app/(recruiter)/postulaciones/`, `frontend/src/features/job-applications/`, `frontend/src/features/analysis/`
- **Dependencias:** T17, T23
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #24 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Listar postulaciones por vacante con filtros por estado y nivel de coincidencia.
- [x] Mostrar resumen, habilidades, nivel, explicación y marca de revisión.
- [x] Permitir el cambio manual de estado y el reintento de análisis con error.

**Criterio de finalización:** el reclutador revisa una postulación y cambia su estado sin acciones automáticas.

**Evidencia:** pruebas de componentes y capturas.

**Avance (01-12-2026):** `/reclutador/vacantes/[id]/postulaciones` (`PostulacionesVacante`): postulaciones de la vacante ordenadas por fecha (el sistema no las prioriza), con filtro por estado (en la API) y por nivel de coincidencia, nivel mostrado con texto ("Coincidencia alta") y marca de perfil para revisar. `/reclutador/postulaciones/[id]` (`DetallePostulacionReclutador`, `PanelAnalisis`): perfil y contacto del candidato, aviso de texto oculto o instrucciones, análisis (nivel, resumen, habilidades detectadas y explicación de los criterios), reintento si quedó con error, consulta automática cada 5 s mientras está en proceso (máximo 2 minutos) y cambio manual de estado con botón "Guardar estado". Ninguna acción es automática. Pruebas: `src/features/job-applications/postulaciones-reclutador.test.tsx` (5).

### T25 — Panel del administrador

- **Tipo:** Código
- **Objetivo:** implementar usuarios, roles y auditoría.
- **Requisitos relacionados:** RF-05, RF-17
- **Archivos afectados:** `frontend/src/app/(admin)/`, `frontend/src/features/users/`, `frontend/src/features/audit/`
- **Dependencias:** T09, T18, T19
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #25 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear la gestión de usuarios internos y el estado de las cuentas.
- [x] Crear la consulta de auditoría.

**Criterio de finalización:** el administrador gestiona usuarios y consulta la auditoría.

**Evidencia:** pruebas de componentes y capturas.

**Avance (01-12-2026):** `/admin/usuarios` (`GestionUsuarios`, `FormularioUsuarioInterno`): creación de administradores y reclutadores (roles fijos), listado con filtros por rol y estado, edición de usuarios internos (nombre, correo, rol y contraseña opcional) y desactivación o reactivación de cualquier cuenta; los datos de un candidato no se editan desde aquí. `/admin/auditoria` (`ConsultaAuditoria`): registros con fecha, usuario, operación y elemento, filtros por operación, elemento y fechas, y paginación de 50. Pruebas: `src/features/users/panel-admin.test.tsx` (4). Ajuste: `Campo` (`src/components/ui.tsx`) acepta un `id` propio para que las etiquetas sigan asociadas cuando hay varios formularios iguales en la página.

### T26 — Integración de extremo a extremo

- **Tipo:** Código
- **Objetivo:** verificar los flujos críticos completos.
- **Requisitos relacionados:** Constitución sección 3 (flujos críticos)
- **Archivos afectados:** `frontend/e2e/`, `frontend/playwright.config.ts`
- **Dependencias:** T20, T21, T22, T23, T24, T25
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #26 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Automatizar con Playwright: registro, inicio de sesión, carga de hoja de vida, postulación y análisis.
- [x] Verificar entradas y salidas entre frontend, API, Claude simulado y Brevo simulado.
- [x] Registrar los defectos en la sección 9.

**Criterio de finalización:** los flujos críticos pasan en Playwright.

**Evidencia:** reporte de Playwright.

**Avance (01-12-2026):** Playwright (`frontend/playwright.config.ts`, `frontend/e2e/`) levanta la API con PostgreSQL y el frontend en modo de producción. Claude y Brevo van simulados solo con variables de entorno: `PROVEEDOR_IA=simulado` (`app/infrastructure/ai/simulado.py`, resultado determinista según las habilidades) y `CORREO_SIMULADO_ARCHIVO` (`app/infrastructure/email/archivo.py`, la prueba lee el enlace de verificación). `flujo-completo.spec.ts`: el administrador crea un reclutador; el reclutador crea y publica una vacante; la candidata se registra, no puede ingresar sin verificar (CP-03), verifica, carga su hoja de vida (el estado civil no se guarda), se postula, la segunda postulación se rechaza (CP-09), ve su postulación sin análisis y no entra al panel del reclutador; el reclutador ve el análisis y cambia el estado a mano; la candidata ve el nuevo estado; el administrador ve la consulta en la auditoría (CP-14). Otra prueba verifica que las cookies de sesión son `httpOnly`, `Secure` y `SameSite=Strict` y no aparecen en `document.cookie`. Trabajo `E2E (Playwright)` en `.github/workflows/ci.yml` con reporte como artefacto. Archivos adicionales del backend: `config.py`, `dependencies.py` y `tests/unit/test_simulados.py`.

**Evidencia registrada:** reporte de Playwright con 2 pruebas aprobadas en la CI: https://github.com/BananoDurisimo/perfilRapido/actions/runs/46757274545 (artefacto reporte-playwright).

## 7. Fase 4 — Pruebas

### T27 — Prueba de sesgo y revisión de privacidad

- **Tipo:** Código
- **Objetivo:** demostrar que el análisis no depende de atributos protegidos.
- **Requisitos relacionados:** RNF-06; Constitución 5.1; CA-12
- **Archivos afectados:** `backend/tests/bias/`, `backend/tests/fixtures/`, `.github/workflows/ci.yml`
- **Dependencias:** T14, T16
- **Responsable:** Felipe Echeverri
- **Estado:** Completada (PR #27 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Crear pares de perfiles ficticios que solo cambian en un atributo protegido.
- [x] Verificar que generan exactamente el mismo texto anonimizado enviado a Claude.
- [x] Activar la prueba en GitHub Actions.
- [x] Revisar que logs, errores y respuestas no expongan datos personales.

**Criterio de finalización:** la prueba de sesgo pasa en cada Pull Request.

**Evidencia:** ejecución de GitHub Actions con la prueba de sesgo.

**Avance (01-12-2026):** pares ficticios que solo cambian en un atributo protegido (16: género, edad con etiqueta y en texto libre, estado civil, origen étnico, color de piel, religión, orientación sexual, embarazo, discapacidad, nacionalidad con etiqueta y en texto libre, opinión política, dirección, fotografía y nombre) en `tests/fixtures/hojas_de_vida.py`. `tests/bias/test_sesgo.py` compara el texto anonimizado (T14) y `tests/bias/test_sesgo_mensaje.py` recorre la cadena real hasta el **mensaje completo enviado a Claude** (PDF → extracción → estructuración → filtro antes de guardar → mensaje anonimizado): los 16 pares producen exactamente el mismo mensaje. La prueba de sesgo corre en cada Pull Request como trabajo obligatorio de GitHub Actions. Revisión de privacidad: `tests/integration/test_privacidad.py` recorre registro, verificación, inicio de sesión fallido, hoja de vida con nombre, teléfono, documento y correo, corrección inválida, postulación y análisis, y comprueba que ninguno de esos datos ni la contraseña aparece en los logs (capturados antes del enmascarado) ni en las respuestas de error, y que el mensaje a Claude no los contiene.

### T28 — Ejecutar pruebas y verificar criterios de aceptación

- **Tipo:** Código
- **Objetivo:** validar los criterios de aceptación del `PROJECT_SPEC.md`.
- **Requisitos relacionados:** CA-01 a CA-13, RNF-01, RNF-07
- **Archivos afectados:** `docs/matriz-pruebas.md`, pruebas en `backend/tests/` y `frontend/` según los defectos encontrados
- **Dependencias:** T26, T27
- **Responsable:** Vicente Rios (valida Mariana López)
- **Estado:** Completada (PR #28 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Ejecutar CP-01 a CP-16 y los casos de error.
- [x] Medir la cobertura de los casos de uso (mínimo 70 %).
- [x] Registrar resultados y comparar con los criterios de aceptación.
- [x] Corregir defectos prioritarios y repetir las pruebas afectadas.

**Criterio de finalización:** todos los criterios de aceptación verificados con evidencia y cobertura mínima del 70 %.

**Evidencia:** `docs/matriz-pruebas.md` y reporte de cobertura.

**Avance (01-12-2026):** `docs/matriz-pruebas.md` relaciona CP-01 a CP-16, los criterios CA-01 a CA-13 y los casos de error de la sección 18 con las pruebas que los demuestran (unitarias, integración con PostgreSQL, sesgo, componentes y extremo a extremo). Cobertura de los casos de uso (`app/application`): 94 % solo con las pruebas unitarias; la CI exige como mínimo 70 % (`--cov-fail-under=70`) con unitarias e integración. Defectos encontrados y corregidos registrados en la sección 9 (E-01 a E-05).

## 8. Fase 5 — Documentación y entrega

### T29 — Documentación

- **Tipo:** Código
- **Objetivo:** dejar el proyecto instalable y comprensible para otro integrante.
- **Requisitos relacionados:** Constitución sección 3 (documentación)
- **Archivos afectados:** `README.md`, `backend/app/*/README.md`, `frontend/src/features/*/README.md`
- **Dependencias:** T28
- **Responsable:** Vicente Rios
- **Estado:** Completada (PR #29 fusionado en `develop` con la CI en verde)

**Actividades:**

- [x] Completar `README.md` y el README de cada módulo.
- [x] Documentar instalación, variables de entorno y ejecución.
- [x] Verificar la documentación OpenAPI.
- [x] Registrar limitaciones y errores conocidos.

**Criterio de finalización:** una persona del equipo instala y ejecuta el proyecto solo con el `README.md`.

**Evidencia:** commit `docs:` y captura de OpenAPI en `/docs`.

**Avance (01-12-2026):** `README.md` completo: funcionalidades por rol, arquitectura, instalación local paso a paso (PostgreSQL, backend con migraciones y primer administrador, frontend), tabla de variables de entorno, comandos, pruebas, despliegue en Render y limitaciones y errores conocidos. README breve por capa del backend (`backend/app/{domain,application,infrastructure,interfaces}/README.md`) y por funcionalidad del frontend (`frontend/src/features/*/README.md`). Para que la instalación funcione solo con el README: el backend lee `backend/.env` si existe (`app/entorno.py`, sin dependencias nuevas; las variables del sistema tienen prioridad). Despliegue en Render (decisión de T01): `render.yaml` (base de datos, API y frontend) y `python -m app.interfaces.cli.preparar_despliegue` (migraciones y administrador inicial desde variables de entorno, porque el plan gratuito no tiene consola); la API y el frontend aceptan direcciones sin esquema como las que entrega Render. La documentación OpenAPI se genera en `/docs` con todos los routers. Pruebas nuevas: `tests/unit/test_entorno.py`, `test_api_admin.py::test_preparar_despliegue_*` y la dirección sin esquema en `sesion.test.ts`.

### T30 — Entrega final

- **Tipo:** Equipo
- **Objetivo:** aprobar y entregar la versión final.
- **Requisitos relacionados:** `PROJECT_SPEC.md` secciones 19 y 24
- **Archivos afectados:** `TASKS.md` (cierre)
- **Dependencias:** T29
- **Responsable:** Mariana López
- **Estado:** Pendiente

**Actividades:**

- [ ] Revisar todos los criterios de aceptación.
- [ ] Comprobar las restricciones de la Constitución.
- [ ] Fusionar a `main` con 2 aprobaciones.
- [ ] Preparar la demostración.
- [ ] Entregar evidencias.

**Criterio de finalización:** versión fusionada en `main` y demostración aprobada por el Product Owner.

**Evidencia:** Pull Request a `main` aprobado y acta o grabación de la demostración.

## 9. Registro de errores

| ID | Error | Tarea relacionada | Estado |
|---|---|---|---|
| E-01 | La revisión de tipos de la CI fallaba: los tipos globales de Next.js (`LayoutProps`) solo existen tras `next dev` o `next build`. Se agregó `next typegen` antes de `tsc`. | T03 | Corregido |
| E-02 | Un error inesperado llegaba al servidor y Uvicorn escribía la traza completa (con el mensaje, que puede tener datos personales) en su log. El middleware de traza responde el error antes. | T05 | Corregido |
| E-03 | Las pruebas de integración creaban usuarios con el mismo correo en varias pruebas del mismo módulo y fallaban por la restricción única. Se usan correos únicos por prueba. | T09, T10 | Corregido |
| E-04 | El anonimizador dejaba pasar datos en casos reales: rangos de años entre paréntesis, "Vivo en" con dirección abreviada, "C.C." sin dos puntos, "Madre de dos hijos" y campos tras un punto. Se ajustaron las reglas y se agregaron a las pruebas. | T14 | Corregido |
| E-05 | La página `/vacantes/[id]` no se generaba: el encabezado leía la ruta (`usePathname`) fuera de `Suspense`, requisito de Cache Components en rutas dinámicas. | T21 | Corregido |
| E-06 | El formulario de vacante perdía la primera habilidad: sus claves salían de un contador a nivel de módulo que daba valores distintos al prerenderizar y en el navegador, así que el nombre del campo no coincidía al guardar. Lo detectó la prueba de extremo a extremo; ahora las claves son deterministas y los campos se leen con FormData. | T23, T26 | Corregido |
| E-07 | En Render el inicio de sesión respondía "La solicitud no se originó en este sitio": la protección CSRF comparaba el origen completo, y detrás del proxy de Render Next.js ve `http://` mientras el navegador envía `https://`. Ahora compara solo el host, tomando el público de `X-Forwarded-Host` o `Host`. | T19 | Corregido (hotfix) |
| E-08 | El flujo programado de borrado por inactividad fallaba en su primer paso: verificaba la configuración dentro de `backend/` antes de descargar el repositorio. Ahora descarga el repositorio primero. | T18 | Corregido (hotfix) |

## 10. Resumen de avance

| Tarea | Responsable | Estado | Evidencia |
|---|---|---|---|
| T01 | Vicente Rios | En revisión | [PR #3](https://github.com/BananoDurisimo/perfilRapido/pull/3); falta la aprobación de los documentos por el PO y el Responsable de datos |
| T02 | Vicente Rios | Completada | [PR #1](https://github.com/BananoDurisimo/perfilRapido/pull/1) |
| T03 | Vicente Rios | Completada | [PR #2](https://github.com/BananoDurisimo/perfilRapido/pull/2) |
| T04 | Vicente Rios | Completada | [PR #4](https://github.com/BananoDurisimo/perfilRapido/pull/4) |
| T05 | Vicente Rios | Completada | [PR #5](https://github.com/BananoDurisimo/perfilRapido/pull/5) |
| T06 | Vicente Rios | Completada | [PR #6](https://github.com/BananoDurisimo/perfilRapido/pull/6) |
| T07 | Vicente Rios | Completada | [PR #7](https://github.com/BananoDurisimo/perfilRapido/pull/7) |
| T08 | Vicente Rios | Completada | [PR #8](https://github.com/BananoDurisimo/perfilRapido/pull/8) |
| T09 | Vicente Rios | Completada | [PR #9](https://github.com/BananoDurisimo/perfilRapido/pull/9) |
| T10 | Vicente Rios | Completada | [PR #10](https://github.com/BananoDurisimo/perfilRapido/pull/10) |
| T11 | Vicente Rios | Completada | [PR #11](https://github.com/BananoDurisimo/perfilRapido/pull/11) |
| T12 | Vicente Rios | Completada | [PR #13](https://github.com/BananoDurisimo/perfilRapido/pull/13) |
| T13 | Vicente Rios | Completada | [PR #14](https://github.com/BananoDurisimo/perfilRapido/pull/14) |
| T14 | Felipe Echeverri | Completada | [PR #12](https://github.com/BananoDurisimo/perfilRapido/pull/12) |
| T15 | Vicente Rios | Completada | [PR #15](https://github.com/BananoDurisimo/perfilRapido/pull/15) |
| T16 | Vicente Rios | Completada | [PR #16](https://github.com/BananoDurisimo/perfilRapido/pull/16) |
| T17 | Vicente Rios | Completada | [PR #17](https://github.com/BananoDurisimo/perfilRapido/pull/17) |
| T18 | Felipe Echeverri | Completada | [PR #18](https://github.com/BananoDurisimo/perfilRapido/pull/18) |
| T19 | Vicente Rios | Completada | [PR #19](https://github.com/BananoDurisimo/perfilRapido/pull/19) |
| T20 | Vicente Rios | Completada | [PR #20](https://github.com/BananoDurisimo/perfilRapido/pull/20) |
| T21 | Vicente Rios | Completada | [PR #21](https://github.com/BananoDurisimo/perfilRapido/pull/21) |
| T22 | Vicente Rios | Completada | [PR #22](https://github.com/BananoDurisimo/perfilRapido/pull/22) |
| T23 | Vicente Rios | Completada | [PR #23](https://github.com/BananoDurisimo/perfilRapido/pull/23) |
| T24 | Vicente Rios | Completada | [PR #24](https://github.com/BananoDurisimo/perfilRapido/pull/24) |
| T25 | Vicente Rios | Completada | [PR #25](https://github.com/BananoDurisimo/perfilRapido/pull/25) |
| T26 | Vicente Rios | Completada | [PR #26](https://github.com/BananoDurisimo/perfilRapido/pull/26) |
| T27 | Felipe Echeverri | Completada | [PR #27](https://github.com/BananoDurisimo/perfilRapido/pull/27) |
| T28 | Vicente Rios | Completada | [PR #28](https://github.com/BananoDurisimo/perfilRapido/pull/28) |
| T29 | Vicente Rios | Completada | [PR #29](https://github.com/BananoDurisimo/perfilRapido/pull/29) |
| T30 | Mariana López | Pendiente (tarea de equipo) | Fusión a `main` con 2 aprobaciones y demostración |

## 11. Checklist final

- [x] Tareas obligatorias terminadas y comprobadas (T02 a T29; T01 y T30 dependen del equipo).
- [x] Requisitos implementados (RF-01 a RF-17, RNF-01 a RNF-07).
- [x] Restricciones respetadas (Constitución 5: sin atributos protegidos, sin obedecer el contenido de los archivos, sin decisiones automáticas).
- [x] Pruebas documentadas (`docs/matriz-pruebas.md`).
- [x] Errores críticos resueltos (sección 9).
- [ ] Código y documentación entregados: falta la fusión a `main` y la demostración (T30).

## 12. Cierre

- **Estado del proyecto:** listo para la entrega (T30). Todo está en `develop`.
- **Tareas completadas:** 28 de 30 (T02 a T29). T01 en revisión (aprobación de documentos por el Product Owner y el Responsable de datos) y T30 pendiente (tarea de equipo).
- **Pruebas ejecutadas en la CI:** backend unitarias e integración con PostgreSQL, prueba de sesgo, frontend (Vitest) y extremo a extremo (Playwright). Cobertura de los casos de uso: 98 % en la CI con unitarias e integración (mínimo exigido 70 %).
- **Errores pendientes:** 0 (sección 9).
- **Observaciones:** para T30 falta abrir el Pull Request de `develop` a `main` con 2 aprobaciones, preparar la demostración y desplegar en Render con las claves reales de Anthropic y Brevo (ver `README.md`).
