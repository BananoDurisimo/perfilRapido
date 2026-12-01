# PerfilRápido

Aplicación web de Recursos Humanos que analiza perfiles de candidatos frente a los requisitos de una vacante para apoyar la decisión de un reclutador humano. El sistema no toma decisiones automáticas de selección o descarte.

> Estado: base del proyecto (T02). El frontend y el backend arrancan, pero aún no hay funcionalidades implementadas.

## Documentos del proyecto (SDD)

- `CONSTITUTION.md` — reglas y restricciones no negociables.
- `PROJECT_SPEC.md` — qué se construye y cómo se verifica.
- `PLAN.md` — cómo se implementa (arquitectura, módulos y fases).
- `TASKS.md` — tareas ordenadas y verificables.

## Estructura

```text
PerfilRapido/
├── .github/workflows/   # integración continua: lint, pruebas y prueba de sesgo
├── docs/                # matriz de pruebas y evidencias
├── frontend/            # Next.js 16 (App Router), TypeScript y Tailwind CSS 4
│   ├── e2e/             # pruebas de extremo a extremo con Playwright
│   └── src/
│       ├── app/         # rutas: (auth), (candidate), (recruiter), (admin), api/
│       ├── features/    # una carpeta por funcionalidad: components, hooks, services, types
│       ├── components/  # componentes compartidos
│       └── lib/         # cliente de la API y esquemas Zod compartidos
└── backend/             # FastAPI (Python 3.12+) con Clean Architecture
    ├── app/
    │   ├── domain/          # entidades y reglas por módulo
    │   ├── application/     # casos de uso por módulo
    │   ├── infrastructure/  # database, ai, email, documents, anonymization, security
    │   └── interfaces/api/  # routers, esquemas Pydantic, errores y dependencias
    ├── tests/           # unit, integration, bias, fixtures (solo datos ficticios)
    └── alembic/         # migraciones de base de datos
```

## Ejecución local (provisional)

La guía completa de instalación y variables de entorno se documenta en T29.

**Requisitos:** Node.js LTS vigente, Python 3.12 o superior y PostgreSQL 16 o superior.

**Variables de entorno:** copia `.env.example` como `backend/.env` y completa al menos `DATABASE_URL`.

**Frontend** (http://localhost:3000):

```bash
cd frontend
npm install
npm run dev
```

**Backend** (http://localhost:8000, documentación OpenAPI en `/docs`):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate      # Windows (en Linux o macOS: source .venv/bin/activate)
pip install -e ".[dev]"
alembic upgrade head        # crea o actualiza el esquema de la base de datos
uvicorn app.main:app --reload
```

## Calidad y pruebas

Las mismas comprobaciones se ejecutan en GitHub Actions en cada Pull Request (`.github/workflows/ci.yml`).

**Backend** (desde `backend/`):

```bash
ruff check .
ruff format --check .
pytest                       # unitarias, integración (requiere DATABASE_URL) y sesgo
```

**Frontend** (desde `frontend/`):

```bash
npm run lint
npm run format:check
npm run typecheck
npm test
```
