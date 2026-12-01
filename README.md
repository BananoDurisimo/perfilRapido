# PerfilRápido

Aplicación web de Recursos Humanos que analiza perfiles de candidatos frente a los requisitos de una vacante para apoyar la decisión de un reclutador humano. El sistema no toma decisiones automáticas de selección o descarte.

> Estado: estructura inicial de carpetas (parte de T02). Aún no hay funcionalidades implementadas.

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
├── frontend/            # Next.js 15+ (App Router), TypeScript y Tailwind CSS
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

## Instalación y ejecución

Pendiente. Se documentará en T29, una vez existan los proyectos de Next.js y FastAPI.
