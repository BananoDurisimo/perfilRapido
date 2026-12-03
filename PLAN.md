# PLAN.md — PerfilRápido

> **Etapa SDD:** 4. Planificación  
> **Propósito:** explicar cómo se implementarán los requisitos aprobados.

| Campo | Valor |
|---|---|
| Proyecto | PerfilRápido |
| Versión | 1.2 |
| Responsable | Mariana López (Product Owner), Felipe Echeverri (Responsable de datos y privacidad), Vicente Rios (Líder técnico) |
| Fecha | 01-12-2026 |
| Estado | Borrador |

## 1. Objetivo del plan

Construir PerfilRápido como una aplicación web de dos partes: un frontend en Next.js con el portal de candidatos y el panel de reclutadores y administradores, y una API en FastAPI con Clean Architecture que concentra la lógica de negocio, la extracción de hojas de vida, la anonimización y la integración con Claude. El resultado es un flujo tipo bolsa de empleo en el que el candidato se registra y se postula, y el reclutador revisa cada postulación con un nivel de coincidencia explicado, sin decisiones automáticas.

## 2. Documentos de referencia

- `CONSTITUTION.md` — versión 1.2
- `PROJECT_SPEC.md` — versión 1.2
- Decisiones aprobadas en la clarificación (30-11-2026): extracción con pdfplumber y python-docx, anonimización con reglas y expresiones regulares, análisis en segundo plano con BackgroundTasks de FastAPI y Brevo como servicio de correo (ver sección 16).

## 3. Tecnologías y dependencias

| Tecnología | Uso | Versión acordada |
|---|---|---|
| Node.js | Entorno de ejecución del frontend | LTS vigente |
| Next.js (App Router), TypeScript y Tailwind CSS | Frontend | Next.js 15+ |
| Zod | Validación de formularios y respuestas en el frontend | Por fijar en la Fase 1 |
| Python y FastAPI | API y lógica de negocio | Python 3.12+ |
| Pydantic | Validación de entradas y salidas de la API | v2 (incluida con FastAPI) |
| PostgreSQL | Base de datos | 16+ |
| SQLAlchemy y Alembic | ORM y migraciones | SQLAlchemy 2 |
| Anthropic API (Claude) | Análisis de perfiles | `claude-haiku-5-5` (configurable) |
| Brevo | Correos de verificación, recuperación de contraseña y decisión sobre una postulación | API transaccional |
| pytest, Vitest, React Testing Library y Playwright | Pruebas | pytest 8+, Vitest 5, React Testing Library 16+ (Playwright en T26) |
| ESLint, Prettier y Ruff | Estilo de código en la integración continua | ESLint 9, Prettier 3, Ruff 0.8+ |

- **Dependencias adicionales (aprobadas por el Líder técnico el 01-12-2026):**
  - `pdfplumber` y `python-docx`: extracción de texto de PDF y DOCX.
  - `filetype`: validación del tipo real del archivo por su firma, no solo la extensión. Reemplaza a `python-magic`, que depende de la librería del sistema `libmagic` y falla en Windows.
  - `SQLAlchemy` 2, `Alembic` y `psycopg` 3: ORM, migraciones y driver de PostgreSQL.
  - `argon2-cffi`: hash de contraseñas con Argon2.
  - `PyJWT`: emisión y validación de tokens JWT.
  - SDK oficial `anthropic` para Python: llamadas a Claude.
  - `httpx`: llamadas a la API transaccional de Brevo.
- **Justificación:** cada una cubre una obligación de la Constitución o del `PROJECT_SPEC.md` (archivos admitidos, hash de contraseñas, JWT, proveedor de IA y correo). No se agrega ninguna otra dependencia sin aprobación.

## 4. Arquitectura técnica

- **Arquitectura:** cliente-servidor con API REST. Backend con Clean Architecture (dominio, casos de uso, infraestructura e interfaz) y un módulo por dominio. Frontend feature-based con Next.js App Router.
- **Justificación:** la Constitución exige que la lógica de negocio viva solo en los casos de uso del backend y que ni el frontend ni las rutas del API accedan directamente a la base de datos o al proveedor de IA.
- **Componentes:**
  - Frontend: portal del candidato, panel del reclutador y panel del administrador.
  - API REST (FastAPI) con módulos de autenticación y usuarios, candidatos, vacantes, postulaciones, análisis y auditoría.
  - Infraestructura: repositorios SQLAlchemy, cliente de Claude, cliente de Brevo, extractor de documentos, anonimizador y servicios de seguridad.
  - Base de datos PostgreSQL.
- **Comunicación entre componentes:**
  - El navegador habla solo con Next.js. Los route handlers de Next.js guardan los JWT en cookies `httpOnly`, `Secure` y `SameSite=Strict` y reenvían cada petición a la API con el token.
  - La API valida el token, el rol y la propiedad del recurso, y llama al caso de uso correspondiente.
  - Los casos de uso usan interfaces (puertos) para la base de datos, Claude y Brevo; las implementaciones viven en infraestructura.
  - El análisis se ejecuta con BackgroundTasks de FastAPI y su estado se guarda en PostgreSQL; el frontend lo consulta.

## 5. Estructura de carpetas

```text
PerfilRapido/
├── CONSTITUTION.md
├── PROJECT_SPEC.md
├── PLAN.md
├── TASKS.md
├── README.md
├── .env.example
├── .github/workflows/        # lint, pruebas y prueba de sesgo
├── docs/                     # matriz de pruebas y evidencias
├── frontend/
│   ├── e2e/                  # pruebas de extremo a extremo con Playwright
│   ├── playwright.config.ts
│   └── src/
│       ├── app/              # rutas: (auth), (candidate), (recruiter), (admin), api/
│       ├── features/         # auth, users, candidates, vacancies, job-applications, analysis, audit
│       ├── components/
│       ├── lib/              # cliente de la API y esquemas Zod compartidos
│       └── proxy.ts          # protección de rutas por rol (antes middleware.ts)
└── backend/
    ├── app/
    │   ├── main.py
    │   ├── domain/           # entidades y reglas por módulo
    │   ├── application/      # casos de uso por módulo
    │   ├── infrastructure/   # database, ai, email, documents, anonymization, security
    │   └── interfaces/api/   # routers, esquemas Pydantic, errores y dependencias de seguridad
    ├── tests/                # unit, integration, bias, fixtures (datos ficticios)
    ├── alembic/
    └── pyproject.toml        # dependencias y configuración de Ruff y pytest
```

Detalle adicional respecto a `PROJECT_SPEC.md` sección 9:
- Se agregan `tests/bias`, `tests/fixtures` y `.github/workflows` para la prueba de sesgo obligatoria en la integración continua.
- Se agregan `frontend/e2e/` para los flujos críticos con Playwright, `proxy.ts` para la protección de rutas por rol y `docs/` para la matriz de pruebas.

## 6. Módulos y responsabilidades

### Módulo 1 — Autenticación y usuarios

- **Responsabilidad:** registro, verificación, acceso, recuperación de contraseña, usuarios internos y roles.
- **Entradas:** datos de registro con aceptación de la política, enlaces de verificación y recuperación, credenciales y datos de usuarios internos.
- **Procesamiento:** valida datos, guarda la contraseña con Argon2, registra la autorización (fecha y versión de la política), genera tokens de un solo uso guardados como hash, envía correos por Brevo, emite JWT (acceso de 15 minutos y renovación de 7 días con revocación) y aplica el límite de intentos.
- **Salidas:** cuentas creadas o activas, sesiones, contraseñas restablecidas y usuarios internos administrados.
- **Requisitos relacionados:** RF-01 a RF-05.

### Módulo 2 — Candidatos

- **Responsabilidad:** hoja de vida y perfil profesional del candidato.
- **Entradas:** archivo PDF o DOCX y correcciones del candidato.
- **Procesamiento:** valida tipo real y tamaño (máximo 5 MB), extrae el texto con pdfplumber o python-docx, detecta texto oculto o en blanco y lo excluye, elimina los atributos protegidos con las reglas del anonimizador **antes de guardar**, estructura formación, experiencia, certificaciones y habilidades, y elimina el archivo original.
- **Salidas:** perfil profesional estructurado sin atributos protegidos, con `requiere_revision` activado si hubo texto sospechoso, o error de validación.
- **Requisitos relacionados:** RF-08, RF-09, RF-10 y RF-16.

### Módulo 3 — Vacantes

- **Responsabilidad:** vacantes y sus requisitos.
- **Entradas:** datos del cargo, requisitos y acciones de publicar o cerrar.
- **Procesamiento:** valida datos, controla los estados borrador, publicada y cerrada, y expone a los candidatos solo las publicadas.
- **Salidas:** vacantes registradas, actualizadas o listadas.
- **Requisitos relacionados:** RF-06 y RF-07.

### Módulo 4 — Postulaciones

- **Responsabilidad:** relación entre candidato y vacante.
- **Entradas:** postulación del candidato y cambios de estado del reclutador.
- **Procesamiento:** verifica hoja de vida procesada, vacante publicada y que no exista una postulación previa; crea la postulación en estado recibida y programa el análisis; permite solo al reclutador cambiar el estado.
- **Salidas:** postulaciones con su estado; para el candidato, sin análisis.
- **Requisitos relacionados:** RF-11, RF-12 y RF-15.

### Módulo 5 — Análisis de perfiles

- **Responsabilidad:** anonimizar, analizar y clasificar.
- **Entradas:** perfil profesional y requisitos de la vacante.
- **Procesamiento:** el anonimizador elimina datos de contacto y atributos protegidos con reglas y expresiones regulares; el contenido se envía a Claude delimitado como datos, nunca como instrucciones; la respuesta se pide en JSON y se valida con Pydantic (resumen, habilidades, nivel alto, medio o bajo y explicación).
- **Salidas:** análisis completado (resumen, habilidades detectadas, nivel y explicación) o con error, visible solo para el reclutador.
- **Requisitos relacionados:** RF-13 y RF-14.

### Módulo 6 — Auditoría

- **Responsabilidad:** trazabilidad de las operaciones sobre datos de candidatos.
- **Entradas:** eventos de consulta, creación, modificación y eliminación.
- **Procesamiento:** registra usuario, operación, fecha y elemento afectado sin datos personales en el detalle; ejecuta el borrado de candidatos cuya `fecha_ultima_actividad` (inicio de sesión, edición del perfil o postulación) supera 12 meses, y lo registra.
- **Salidas:** registros de auditoría consultables por el administrador.
- **Requisitos relacionados:** RF-16 y RF-17.

## 7. Flujo técnico

1. **Recepción de entrada:** el navegador envía la petición a Next.js, que valida con Zod y la reenvía a la API con el JWT de la cookie.
2. **Validación:** la API valida el esquema con Pydantic, el token, el rol y que el recurso pertenezca al usuario cuando es candidato.
3. **Procesamiento:** el caso de uso aplica las reglas de negocio (por ejemplo, postulación única y vacante publicada) y registra la operación en auditoría.
4. **Integración:** al crear una postulación se programa una tarea en segundo plano que anonimiza el perfil, llama a Claude, compara con los requisitos y guarda el resultado; los correos se envían por Brevo.
5. **Presentación o almacenamiento:** los datos se guardan en PostgreSQL y el frontend muestra a cada rol solo lo que le corresponde.

**Ejemplo de postulación:** candidato se postula → validar vacante y duplicado → crear postulación → anonimizar → analizar con Claude → validar JSON → guardar análisis → reclutador revisa y cambia el estado.

## 8. Diseño de datos

| Dato | Tipo | Origen | Destino |
|---|---|---|---|
| Datos de registro y aceptación de la política | Texto / Booleano / Fecha | Formulario de registro | Tablas Usuario, Candidato y Autorización |
| Token de verificación o recuperación | Texto (hash) / Fecha | Módulo de autenticación | Tabla TokenCuenta y correo de Brevo |
| Hoja de vida | Archivo PDF o DOCX | Candidato | Memoria temporal del backend; se elimina tras la extracción |
| Perfil profesional (sin atributos protegidos) | Texto estructurado / Booleano (`requiere_revision`) | Extractor filtrado por el anonimizador y correcciones del candidato | Tablas Candidato y HabilidadCandidato |
| Vacante y requisitos | Texto / Entero | Reclutador | Tablas Vacante y RequisitoVacante |
| Postulación | Entero / Texto / Fecha | Candidato | Tabla Postulación |
| Perfil anonimizado | Texto | Anonimizador | API de Claude (no se guarda) |
| Resultado del análisis | JSON validado | Claude | Tabla Análisis |
| Evento de auditoría | Texto / Fecha | Casos de uso | Tabla Auditoría |

- **Persistencia:** PostgreSQL 16+ con cifrado en reposo, esquema versionado con Alembic. Contraseñas y tokens solo como hash. No se guardan atributos protegidos ni el archivo original.
- **Validaciones:** Zod en el frontend y Pydantic en el backend; tipo real y tamaño del archivo; correo único; postulación única por candidato y vacante (restricción única en la base de datos); estados válidos de vacante, postulación y análisis; consultas solo mediante el ORM.
- **Marca de revisión:** el indicador `requiere_revision` vive en Candidato (`PROJECT_SPEC.md` 1.2), porque el texto oculto se detecta al extraer la hoja de vida y no en cada postulación. Cumple la restricción 5.2 de la Constitución.

## 9. Diseño de interfaz

- **Tipo:** web.
- **Pantallas:** acceso (inicio de sesión, registro, verificación y recuperación); portal del candidato (vacantes publicadas, mi perfil y mis postulaciones); panel del reclutador (dashboard, vacantes, postulaciones y análisis); panel del administrador (usuarios, roles y auditoría).
- **Controles principales:** formularios validados con Zod, casilla de aceptación de la política con enlace, carga de archivo con aviso de formato y tamaño, buscador de vacantes, filtros por estado y nivel de coincidencia, selector de estado de la postulación e indicador de análisis en proceso.
- **Interacciones:** cada rol ve solo su sección según el JWT; el candidato sigue el flujo registro → verificación → hoja de vida → postulación → estado; el reclutador sigue vacante → publicación → postulaciones → análisis → cambio de estado.

## 10. Fases de implementación

Cada fase corresponde a una fase de `TASKS.md`.

### Fase 1 — Preparación

- **Objetivo:** cerrar las decisiones pendientes y dejar listo el entorno y la base del proyecto.
- **Actividades:** resolver las decisiones de la sección 16, crear el repositorio con Gitflow, estructura de carpetas, `.env.example`, configuración de ESLint, Prettier y Ruff, GitHub Actions, PostgreSQL con SQLAlchemy y Alembic, migración inicial de entidades y formato único de errores.
- **Entregable:** proyecto que compila, con integración continua en verde y base de datos migrada.
- **Tareas:** T01 a T05.

### Fase 2 — Núcleo funcional

- **Objetivo:** implementar la lógica de negocio del backend.
- **Actividades:** autenticación completa (registro, verificación con Brevo, JWT, recuperación, roles y límite de intentos); vacantes; carga y validación de hojas de vida; anonimizador; extracción filtrada por el anonimizador; gestión del perfil; postulaciones; análisis con Claude en segundo plano; auditoría y borrado por inactividad.
- **Entregable:** API documentada con OpenAPI y pruebas unitarias de los casos de uso.
- **Tareas:** T06 a T18.

### Fase 3 — Interfaz e integración

- **Objetivo:** conectar el frontend con la API.
- **Actividades:** route handlers de Next.js con cookies seguras y protección de rutas; pantallas de acceso; portal del candidato; panel del reclutador; panel del administrador; pruebas de extremo a extremo con Playwright.
- **Entregable:** flujos completos del candidato, reclutador y administrador funcionando de extremo a extremo.
- **Tareas:** T19 a T26.

### Fase 4 — Pruebas

- **Objetivo:** comprobar requisitos, seguridad y ausencia de sesgo.
- **Actividades:** prueba de sesgo en la integración continua, revisión de privacidad y de control de acceso por propietario, ejecución de los casos de prueba, verificación de cobertura del 70 % y corrección de defectos.
- **Entregable:** criterios de aceptación verificados y matriz de pruebas en `docs/`.
- **Tareas:** T27 y T28.

### Fase 5 — Documentación y entrega

- **Objetivo:** dejar el proyecto documentado y entregar la versión final.
- **Actividades:** README general y por módulo, verificación de OpenAPI, registro de limitaciones, fusión a `main` con 2 aprobaciones y demostración.
- **Entregable:** versión final en `main` aprobada por el Product Owner.
- **Tareas:** T29 y T30.

## 11. Estrategia de pruebas

- **Unitarias:** casos de uso del backend con pytest (cobertura mínima del 70 %), anonimizador, extractor, reglas de postulación y validaciones Zod; componentes con Vitest y React Testing Library.
- **Integración:** endpoints de la API contra una base de datos PostgreSQL de prueba, con Claude y Brevo simulados.
- **Funcionales:** flujos críticos con Playwright: registro de candidato, inicio de sesión, carga de hoja de vida, postulación y análisis.
- **Errores:** archivos no permitidos, mayores a 5 MB o con texto oculto; postulación duplicada; enlaces vencidos; exceso de intentos; acceso a datos de otro candidato; fallos de Claude o de Brevo.
- **Prueba de sesgo:** perfiles ficticios equivalentes que solo cambian en un atributo protegido deben producir exactamente el mismo texto anonimizado enviado a Claude. Se ejecuta en cada Pull Request sin llamar a la API real.
- **Rendimiento (RNF-01):** la creación de una postulación responde en menos de 2 segundos con Claude simulado, sin esperar al análisis.

| Requisito | Prueba | Evidencia |
|---|---|---|
| RF-01 | CP-01 y CP-02: registro válido y sin aceptar la política | Reporte de pytest y Playwright |
| RF-02 | CP-03: ingreso sin verificar el correo | Reporte de pytest |
| RF-03 | CP-04: contraseña incorrecta | Reporte de pytest y Playwright |
| RF-04 | CP-05: recuperación con enlace válido | Reporte de pytest |
| RF-06 | CP-06: publicar una vacante | Reporte de pytest |
| RF-08 | CP-07: archivo no permitido o mayor a 5 MB | Reporte de pytest |
| RF-09 | CP-08: extracción sin atributos protegidos y eliminación del archivo | Reporte de pytest |
| RF-09 | CP-15: hoja de vida con texto oculto marcada para revisión | Reporte de pytest |
| RNF-01 | CP-16: postulación responde en menos de 2 segundos | Reporte de pytest |
| RF-11 | CP-09: postulación duplicada | Reporte de pytest y Playwright |
| RF-12 | CP-10: acceso a postulaciones ajenas | Reporte de pytest |
| RF-13 | CP-11: envío a Claude sin datos protegidos y prueba de sesgo | Reporte de pytest en GitHub Actions |
| RF-15 | CP-12: candidato intenta cambiar un estado | Reporte de pytest |
| RF-16 | CP-13: eliminación de cuenta | Reporte de pytest |
| RF-17 | CP-14: consulta registrada en auditoría | Reporte de pytest |

## 12. Seguridad y errores

- **Riesgos:** acceso a datos de otros candidatos, robo de sesión, inyección de instrucciones en hojas de vida, fuga de datos personales a la IA o a los logs, fuerza bruta en el inicio de sesión y exposición de secretos.
- **Validaciones:** JWT en cookies `httpOnly`, `Secure` y `SameSite=Strict`; control por rol y por propietario en cada endpoint; esquemas Pydantic y Zod; consultas solo por el ORM; límite de intentos de inicio de sesión, registro y recuperación; tipo real y tamaño de archivo; detección de texto oculto; anonimización antes de Claude; secretos solo en variables de entorno.
- **Respuesta ante fallos:** todas las respuestas de error usan código, mensaje legible e identificador de traza, sin trazas internas ni datos personales; si Claude falla, el análisis queda con error y el reclutador puede reintentarlo; si Brevo falla, el usuario puede pedir el reenvío del correo.

## 13. Riesgos técnicos

| Riesgo | Impacto | Mitigación |
|---|---|---|
| La anonimización con reglas deja pasar un dato protegido | Alto | Conjunto amplio de perfiles ficticios de prueba, prueba de sesgo en cada Pull Request y revisión del Responsable de datos |
| Texto oculto con instrucciones en una hoja de vida | Alto | Detección con pdfplumber, contenido delimitado como datos en el prompt y marca de revisión |
| Hojas de vida escaneadas sin texto extraíble | Medio | Informar que no se pudo procesar el documento; el OCR queda fuera de alcance |
| BackgroundTasks pierde tareas si el servidor se reinicia | Medio | Estado del análisis en PostgreSQL y opción de reintento para análisis pendientes o con error |
| Respuesta de Claude con formato inválido | Medio | Validación del JSON con Pydantic y estado de error con reintento |
| Costos o límites de la API de Claude | Medio | Un análisis por postulación y sin reanálisis automático |
| Límites del plan de Brevo | Bajo | Monitorear el volumen de envíos y revisar el plan antes de producción |

## 14. Control de versiones

- **Repositorio:** PerfilRapido (GitHub): https://github.com/BananoDurisimo/perfilRapido
- **Rama principal:** `main` (producción), con `develop` como rama de integración.
- **Estrategia de integración:** Gitflow con ramas `feature/*`, `release/*` y `hotfix/*`. GitHub Actions ejecuta lint, pruebas y la prueba de sesgo; no se fusiona ningún Pull Request con fallos.
- **Reglas para commits y revisiones:** Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`). Cada Pull Request requiere 1 aprobación; los dirigidos a `main` requieren 2.

## 15. Criterios para iniciar la implementación

- [ ] Constitución aprobada.
- [ ] Especificación revisada.
- [ ] Preguntas críticas de clarificación resueltas.
- [ ] Arquitectura y dependencias aprobadas.
- [ ] Responsabilidades de módulos definidas.
- [ ] Estrategia de pruebas definida.

## 16. Decisiones técnicas

| Fecha | Decisión | Justificación | Responsable |
|---|---|---|---|
| 30-11-2026 | Extraer el texto con pdfplumber (PDF) y python-docx (DOCX) | La extracción debe hacerse en el backend antes de la anonimización; pdfplumber permite detectar texto oculto o en blanco | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026) |
| 30-11-2026 | Anonimizar con reglas y expresiones regulares | Cumple la restricción 5.1 sin dependencias nuevas y con resultados deterministas para la prueba de sesgo | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026) |
| 30-11-2026 | Ejecutar el análisis con BackgroundTasks de FastAPI | Cumple el RNF-01 sin agregar infraestructura fuera de la Constitución | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026) |
| 30-11-2026 | Usar Brevo como servicio de correo transaccional | Cubre la verificación de cuenta y la recuperación de contraseña permitidas en la Constitución | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026) |
| 01-12-2026 | Filtrar los atributos protegidos con las reglas del anonimizador antes de guardar el perfil; el anonimizador (T14) se implementa antes de la extracción (T12) | La Constitución 6 prohíbe guardar atributos protegidos, no solo enviarlos a la IA | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026 y por Felipe Echeverri (Responsable de datos) el 03-12-2026) |
| 01-12-2026 | Usar Next.js 16.4.6 (cumple "15+"), React 19.3 y Tailwind CSS 4.3; la protección de rutas por rol va en `src/proxy.ts`, que en Next.js 16 reemplaza a `middleware.ts`. Backend con FastAPI 0.165 y Uvicorn 0.55 como servidor ASGI | Versiones estables vigentes al iniciar T02; `middleware.ts` está obsoleto en Next.js 16 | Equipo PerfilRápido (aprobado por el Líder técnico el 01-12-2026) |
| 01-12-2026 | Cambiar el modelo por defecto a `claude-haiku-5-5` (configurable con `MODELO_CLAUDE`) | Reduce el costo por análisis de unos USD 0,05 a unos USD 0,002, suficiente para el proyecto; Haiku no admite el respaldo `fallbacks`, así que un rechazo de seguridad deja el análisis con error reintentable | Líder técnico |
| 01-12-2026 | Usar el modelo `claude-opus-5-5` para el análisis (reemplazada por la decisión anterior) | Modelo actual recomendado para análisis con explicación; si el costo lo exige, se puede cambiar a `claude-sonnet-5-5` o `claude-haiku-5-5` sin tocar la arquitectura | Líder técnico |
| 01-12-2026 | Desplegar en Render: backend (web service), frontend (web service Node) y PostgreSQL gestionado | Plan gratuito y despliegue desde GitHub; la base gratuita vence a los 30 días, por lo que la entrega usa un plan de pago o se recrea | Líder técnico |
| 01-12-2026 | Ejecutar el borrado por inactividad con un flujo programado diario de GitHub Actions que corre el script de borrado contra la base de datos | Sin costo en un repositorio público y sin infraestructura nueva; los cron jobs de Render son de pago | Líder técnico |
| 01-12-2026 | Usar `filetype` en lugar de `python-magic` y agregar `SQLAlchemy` 2, `Alembic` y `psycopg` 3 | `filetype` no depende de librerías del sistema; el driver es necesario para PostgreSQL | Líder técnico |

## 17. Resultado esperado

Un repositorio con frontend en Next.js y API en FastAPI organizados por módulos, base de datos PostgreSQL versionada con Alembic e integración continua que ejecuta lint, pruebas y la prueba de sesgo. El candidato puede registrarse, verificar su correo, cargar su hoja de vida y postularse; el reclutador puede publicar vacantes y revisar cada postulación con un análisis anonimizado, explicado y sin decisiones automáticas; y el administrador puede gestionar usuarios y consultar la auditoría.
