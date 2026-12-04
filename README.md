# PerfilRápido

Aplicación web de Recursos Humanos tipo bolsa de empleo. Los candidatos se registran, cargan su hoja de vida y se postulan a vacantes; el reclutador revisa cada postulación con un análisis hecho por IA (Claude) sobre el perfil **anonimizado**, con un nivel de coincidencia alto, medio o bajo y la explicación de los criterios. **El sistema nunca toma decisiones automáticas:** el estado de cada postulación lo cambia una persona.

Cumple la Ley 1581 de 2012: autorización expresa al registrarse, no se guardan atributos protegidos (edad, género, estado civil, religión, origen étnico, dirección…), la hoja de vida original se elimina tras extraer la información, los datos de contacto no se envían a la IA, todo queda en auditoría y las cuentas inactivas por 12 meses se borran.

## Aplicación en línea

| Qué | Enlace |
|---|---|
| Aplicación | <https://perfilrapido-web.onrender.com> |
| Iniciar sesión | <https://perfilrapido-web.onrender.com/login> |
| Registro de candidatos | <https://perfilrapido-web.onrender.com/registro> |
| Política de datos | <https://perfilrapido-web.onrender.com/politica-de-datos> |
| Documentación de la API (OpenAPI) | <https://perfilrapido-api.onrender.com/docs> |

En el plan gratuito de Render la primera visita puede tardar cerca de un minuto.

## Contenido

1. [Funcionalidades](#funcionalidades)
2. [Arquitectura](#arquitectura)
3. [Instalación local](#instalación-local)
4. [Variables de entorno](#variables-de-entorno)
5. [Pruebas](#pruebas)
6. [Despliegue en Render](#despliegue-en-render)
7. [Limitaciones y errores conocidos](#limitaciones-y-errores-conocidos)
8. [Documentos del proyecto](#documentos-del-proyecto)

## Funcionalidades

| Rol | Qué puede hacer |
|---|---|
| **Candidato** | Registrarse aceptando la política de datos, verificar su correo, recuperar la contraseña, buscar vacantes publicadas, escuchar una vacante en voz alta, cargar su hoja de vida (PDF o DOCX, máx. 5 MB), corregir los datos extraídos, postularse, ver el estado de sus postulaciones (sin el análisis) y eliminar su cuenta. |
| **Reclutador** | Ver un resumen, crear vacantes con requisitos, publicarlas y cerrarlas, revisar las postulaciones con el análisis (nivel, resumen, habilidades y explicación), ver la marca de perfil para revisar (texto oculto o instrucciones en la hoja de vida), reintentar un análisis con error y cambiar el estado manualmente. Al seleccionar o no seleccionar, el candidato recibe un correo (con dirección, fecha, hora y teléfono del encuentro si fue seleccionado). |
| **Administrador** | Crear y editar administradores y reclutadores (roles fijos), desactivar o reactivar cuentas y consultar la auditoría. |

## Arquitectura

```text
Navegador ──► Next.js (frontend) ──► FastAPI (API) ──► PostgreSQL
              route handlers con        Clean Architecture      │
              cookies httpOnly          ├─► Claude (análisis, perfil anonimizado)
                                        └─► Brevo (correos de verificación, recuperación y resultado)
```

- **Frontend** (`frontend/`): Next.js 16 (App Router), TypeScript, Tailwind CSS 4, Zod. El navegador solo habla con Next.js: los tokens JWT viven en cookies `httpOnly`, `Secure` y `SameSite=Strict` y el route handler `/api/backend/...` los agrega al llamar a la API. `src/proxy.ts` orienta la navegación por rol.
- **Backend** (`backend/`): FastAPI con Clean Architecture por módulo (`domain`, `application`, `infrastructure`, `interfaces`). SQLAlchemy 2 y Alembic sobre PostgreSQL 16. El análisis corre en segundo plano (la postulación responde en menos de 2 s).
- Cada carpeta de módulo tiene su `README.md` con el detalle.

```text
PerfilRapido/
├── .github/workflows/   # CI (lint, pruebas, sesgo, E2E) y borrado diario por inactividad
├── docs/                # matriz de pruebas
├── render.yaml          # despliegue en Render
├── frontend/            # Next.js: src/app (rutas), src/features (por funcionalidad), e2e (Playwright)
└── backend/             # FastAPI: app/{domain,application,infrastructure,interfaces}, tests, alembic
```

## Instalación local

**Requisitos:** Python 3.12 o superior, Node.js 24 (LTS) y PostgreSQL 16 o superior.

### 1. Base de datos

Con Docker:

```bash
docker run --name perfilrapido-db -e POSTGRES_USER=perfilrapido -e POSTGRES_PASSWORD=perfilrapido -e POSTGRES_DB=perfilrapido -p 5432:5432 -d postgres:16
```

O con un PostgreSQL instalado, creando una base vacía llamada `perfilrapido`.

### 2. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows; en Linux o macOS: source .venv/bin/activate
pip install -r requirements.txt && pip install --no-deps -e .
```

`requirements.txt` fija la versión exacta de cada dependencia (la misma en Render y en la CI). Para actualizarlas, edite `pyproject.toml` y regenere el archivo con el comando de su encabezado.

Cree `backend/.env` a partir de [`.env.example`](.env.example) (raíz del repositorio) con al menos:

```dotenv
DATABASE_URL=postgresql://perfilrapido:perfilrapido@localhost:5432/perfilrapido
JWT_SECRET_KEY=una-clave-larga-y-aleatoria-de-al-menos-32-caracteres
FRONTEND_URL=http://localhost:3000
```

Aplique las migraciones, cree el primer administrador y arranque la API:

```bash
alembic upgrade head
python -m app.interfaces.cli.crear_administrador --nombre "Su nombre" --correo admin@sudominio.com
uvicorn app.main:app --reload
```

La contraseña del administrador se pide por teclado. La API local queda en `http://localhost:8000` y su documentación en `http://localhost:8000/docs` (en línea: <https://perfilrapido-api.onrender.com/docs>).

Sin `BREVO_API_KEY`, los enlaces de verificación y recuperación se escriben en el log de la API (copie el enlace en el navegador). Sin `ANTHROPIC_API_KEY`, los análisis quedan con error y se pueden reintentar cuando configure la clave; para probar sin Claude real use `PROVEEDOR_IA=simulado`.

### 3. Frontend

```bash
cd frontend
npm install
```

Cree `frontend/.env.local` con:

```dotenv
API_BASE_URL=http://localhost:8000
```

Opcional: defina la misma `CLAVE_PROXY` en `backend/.env` y en `frontend/.env.local` para que los límites de intentos usen la IP de cada navegador.

Y arranque:

```bash
npm run dev
```

La aplicación local queda en `http://localhost:3000`. Ingrese en `http://localhost:3000/login` con el administrador creado; los candidatos se registran en `/registro` (en línea: <https://perfilrapido-web.onrender.com>).

### Comandos útiles del backend

| Comando (en `backend/`) | Para qué |
|---|---|
| `python -m app.interfaces.cli.crear_administrador --nombre ... --correo ...` | Crear un administrador (la contraseña se pide por teclado o se toma de `ADMIN_CONTRASENA`). |
| `python -m app.interfaces.cli.reintentar_analisis` | Traducir las vacantes pendientes y reintentar los análisis pendientes, con error o que quedaron a medias tras reiniciar el servidor (Render lo ejecuta en segundo plano al arrancar). |
| `python -m app.interfaces.cli.borrar_inactivos` | Borrar candidatos con más de 12 meses de inactividad y los tokens vencidos (lo hace a diario un flujo de GitHub Actions). |
| `python -m app.interfaces.cli.preparar_despliegue` | Migraciones y administrador inicial desde variables de entorno (lo usa Render al arrancar; no llama a la IA). |

## Variables de entorno

La plantilla completa está en [`.env.example`](.env.example). El backend lee `backend/.env` si existe (las variables del sistema tienen prioridad); el frontend lee `frontend/.env.local`.

| Variable | Dónde | Obligatoria | Descripción |
|---|---|---|---|
| `DATABASE_URL` | API | Sí | Conexión a PostgreSQL (`postgresql://usuario:clave@host:5432/base`). |
| `JWT_SECRET_KEY` | API | Sí en producción | Clave para firmar los JWT (mínimo 32 caracteres). Sin ella se usa una temporal y las sesiones se pierden al reiniciar. |
| `FRONTEND_URL` | API | Sí | URL pública del frontend; los enlaces de los correos apuntan aquí. |
| `ANTHROPIC_API_KEY` | API | Para el análisis | Clave de la API de Claude. |
| `MODELO_CLAUDE` | API | No | Modelo de Claude (por defecto `claude-haiku-5-5`, el de menor costo: unos USD 0,002 por análisis). Con `claude-opus-5-5` el análisis es más profundo y cuesta unas 25 veces más. |
| `BREVO_API_KEY` | API | Para enviar correos | Clave de Brevo. |
| `BREVO_REMITENTE` | API | Con Brevo | Correo remitente verificado en Brevo. |
| `ADMIN_CORREO`, `ADMIN_CONTRASENA`, `ADMIN_NOMBRE` | API | No | Administrador inicial que crea `preparar_despliegue`. |
| `PROVEEDOR_IA=simulado`, `CORREO_SIMULADO_ARCHIVO` | API | Solo pruebas | Claude y Brevo simulados para las pruebas de extremo a extremo. Nunca en producción. |
| `API_BASE_URL` | Frontend | Sí | URL de la API vista desde el servidor de Next.js. |
| `CLAVE_PROXY` | API y frontend | En producción | Clave compartida (la misma en los dos). Con ella la API acepta la IP real del navegador que envía Next.js para los límites de intentos; sin ella, todos los usuarios cuentan como una sola IP. Render la genera y la copia sola. |

Nunca suba archivos `.env` al repositorio (ya están en `.gitignore`).

## Pruebas

| Qué | Comando |
|---|---|
| Backend: estilo | `ruff check . && ruff format --check .` (en `backend/`) |
| Backend: unitarias e integración | `pytest tests/unit tests/integration --cov=app/application` — las de integración necesitan `DATABASE_URL` con una base vacía; sin ella se omiten. |
| Prueba de sesgo | `pytest tests/bias` |
| Frontend: estilo y tipos | `npm run lint && npm run format:check && npx next typegen && npx tsc --noEmit` (en `frontend/`) |
| Frontend: componentes | `npm test` |
| Extremo a extremo | `npm run test:e2e` — necesita PostgreSQL migrado, `DATABASE_URL`, un administrador (`E2E_ADMIN_CORREO`, `E2E_ADMIN_CONTRASENA`) y `npx playwright install chromium`. |

La [CI de GitHub Actions](https://github.com/BananoDurisimo/perfilRapido/actions) ejecuta todo en cada Pull Request (con PostgreSQL 16) y exige una cobertura mínima del 70 % en los casos de uso. La relación entre casos de prueba, criterios de aceptación y pruebas está en [`docs/matriz-pruebas.md`](docs/matriz-pruebas.md).

## Despliegue en Render

1. En [Render](https://dashboard.render.com/blueprints): **New → Blueprint** y conecte este repositorio. [`render.yaml`](render.yaml) crea la base de datos, la API y el frontend.
2. Complete las variables que pide: `ANTHROPIC_API_KEY`, `BREVO_API_KEY`, `BREVO_REMITENTE`, `ADMIN_CORREO`, `ADMIN_CONTRASENA`, y las URL públicas de cada servicio: `FRONTEND_URL` en la API (`https://perfilrapido-web.onrender.com`) y `API_BASE_URL` en el frontend (`https://perfilrapido-api.onrender.com`, sin barra final). Render muestra la URL de cada servicio en su página; si cambia, actualice la variable y vuelva a desplegar.
3. Al arrancar, la API aplica las migraciones y crea el administrador inicial. Ingrese con él en <https://perfilrapido-web.onrender.com/login>.
4. Para el borrado diario por inactividad, agregue en GitHub el secreto `DATABASE_URL` (Settings → Secrets and variables → Actions) con la URL **externa** de la base de Render.

## Limitaciones y errores conocidos

- **Plan gratuito de Render:** la base de datos vence a los 30 días y los servicios se suspenden sin uso (la primera petición tarda). Para la entrega final se recomienda un plan de pago.
- **Límite de intentos en memoria:** sirve con una instancia de la API; con varias, cada una cuenta por separado.
- **Análisis en segundo plano:** si el servidor se reinicia durante un análisis, queda "en procesamiento"; pasados 10 minutos se puede reintentar desde el detalle de la postulación, y al arrancar la API se reintenta solo (`reintentar_analisis`).
- **Sesión con varias instancias del frontend:** las renovaciones simultáneas de la sesión se agrupan en la memoria de Next.js; con más de una instancia habría que dar en la API un margen de segundos al token rotado.
- **Listados del reclutador:** devuelven como máximo 500 postulaciones por consulta (`limite` y `desplazamiento` para pedir las siguientes).
- **Correo de la decisión:** si Brevo no responde, el estado no cambia y se reintenta. Para corregir un encuentro ya enviado, pase la postulación a "En revisión" y selecciónela de nuevo (se envía otro correo). Las cuentas de demostración no reciben correos.
- **Lectura en voz alta:** solo usa voces instaladas en el dispositivo, para no enviar el texto a otros servicios. Si no hay una en el idioma, se avisa.
- **Anonimizador por reglas:** no detecta el género implícito en la forma de una palabra ("ingeniera"/"ingeniero") ni atributos escritos de formas no previstas. Las reglas y su conjunto de pruebas se amplían en [`backend/app/infrastructure/anonymization/`](backend/app/infrastructure/anonymization/) y [`backend/tests/fixtures/hojas_de_vida.py`](backend/tests/fixtures/hojas_de_vida.py).
- **Extracción de hojas de vida:** las hojas de vida escaneadas (imagen sin texto) o con diseños muy irregulares no se estructuran bien; el candidato puede corregir sus datos en "Mi perfil".
- **Política de datos:** [`/politica-de-datos`](https://perfilrapido-web.onrender.com/politica-de-datos) resume la [Constitución](CONSTITUTION.md); el texto legal definitivo debe aprobarlo el Responsable de datos.
- Los defectos encontrados durante el desarrollo y su corrección están en [`TASKS.md`](TASKS.md) sección 9.

## Documentos del proyecto

- [`CONSTITUTION.md`](CONSTITUTION.md): reglas y restricciones no negociables.
- [`PROJECT_SPEC.md`](PROJECT_SPEC.md): qué se construye y cómo se verifica.
- [`PLAN.md`](PLAN.md): arquitectura, módulos, decisiones técnicas.
- [`TASKS.md`](TASKS.md): tareas, estado y evidencias.
- [`docs/matriz-pruebas.md`](docs/matriz-pruebas.md): casos de prueba y criterios de aceptación con sus pruebas.
