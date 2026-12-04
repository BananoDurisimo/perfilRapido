# CONSTITUTION.md — PerfilRápido

> **Etapa SDD:** 1. Constitución
> **Propósito:** definir reglas y restricciones para el equipo y los agentes de IA.

| Campo | Valor |
|---|---|
| Proyecto | PerfilRápido |
| Versión | 1.4 |
| Responsables | Mariana López (Product Owner), Vicente Rios (Líder técnico), Felipe Echeverri (Responsable de datos y privacidad) |
| Fecha | 04-12-2026 |
| Estado | Aprobado |

## 1. Propósito

PerfilRápido es una aplicación web de Recursos Humanos con flujo tipo bolsa de empleo: los candidatos se registran y se postulan a vacantes, y el sistema analiza sus hojas de vida, extrae sus habilidades y las compara con los requisitos de la vacante para apoyar la decisión de un reclutador humano en los procesos de selección.

- **Usuarios:**
  - **Administrador:** gestiona los usuarios internos, les asigna uno de los roles fijos y consulta la auditoría.
  - **Reclutador:** crea y publica vacantes, revisa las postulaciones recibidas y consulta los análisis.
  - **Candidato:** se registra por cuenta propia, gestiona su perfil y hoja de vida, se postula a vacantes publicadas y consulta el estado de sus postulaciones. No ve el análisis ni el nivel de coincidencia.
- **Registro:** solo los candidatos se registran por cuenta propia, con verificación de correo electrónico. Las cuentas de administrador y reclutador las crea un administrador.
- **Resultado del análisis:** para cada candidato y vacante, el sistema entrega un resumen del perfil, las habilidades detectadas, un nivel de coincidencia (alto, medio o bajo) y una explicación de los criterios que lo justifican.
- **Decisión final:** siempre la toma una persona. El sistema no descarta, rechaza ni selecciona candidatos de forma automática.
- **Fuera de alcance:** gestión de entrevistas, contratación, nómina y mensajería directa entre reclutador y candidato. El correo con el resultado de la postulación y los datos de un encuentro es un aviso de una sola vía: el sistema no agenda ni gestiona entrevistas.

## 2. Tecnologías obligatorias

| Tecnología | Uso | Justificación |
|---|---|---|
| Next.js 15+ (App Router) + TypeScript + Tailwind CSS, sobre Node.js LTS vigente | Frontend | App web rápida con SSR y buen ecosistema para dashboards de reclutadores y portal de candidatos. Arquitectura feature-based. |
| FastAPI (Python 3.12+) | Backend / API | Núcleo de la lógica de negocio y de la integración con IA. Clean Architecture: capas de dominio, casos de uso, infraestructura e interfaz. |
| PostgreSQL 16+ + SQLAlchemy 2 | Base de datos | Modela candidatos, vacantes, postulaciones, habilidades, evaluaciones, permisos y auditoría con integridad relacional. |
| Alembic | Migraciones | Control versionado del esquema de base de datos. |

- **Autenticación:** el backend (FastAPI) emite y valida los tokens JWT. El frontend los guarda en cookies `httpOnly`, `Secure` y `SameSite=Strict`, y los reenvía en cada petición.

## 3. Principios de desarrollo

1. **Organización modular**
   - Frontend: una carpeta por funcionalidad (`features/<funcionalidad>`) con sus componentes, hooks, servicios y tipos.
   - Backend: un módulo por dominio (usuarios, candidatos, vacantes, postulaciones, análisis y auditoría), cada uno organizado en las capas de Clean Architecture.
2. **Separación de responsabilidades**
   - La lógica de negocio vive únicamente en la capa de casos de uso del backend.
   - El frontend y las rutas del API no acceden directamente a la base de datos ni al proveedor de IA.
3. **Manejo de errores**
   - El API responde todos los errores con un formato único: código, mensaje legible e identificador de traza.
   - Los mensajes de error no exponen trazas internas ni datos personales.
   - Todos los errores se registran en logs sin datos personales.
4. **Pruebas y documentación**
   - Backend: pruebas con pytest y cobertura mínima del 70 % en los casos de uso.
   - Frontend: pruebas con Vitest y React Testing Library.
   - Flujos críticos (registro de candidato, inicio de sesión, carga de hoja de vida, postulación y análisis): pruebas de extremo a extremo con Playwright.
   - El API se documenta con OpenAPI, generado por FastAPI. Cada módulo tiene un README breve.

## 4. Convenciones de programación

| Elemento | TypeScript / Next.js | Python / FastAPI |
|---|---|---|
| Archivos | `kebab-case`; componentes en `PascalCase.tsx`; archivos reservados de Next.js (`page.tsx`, `layout.tsx`, `route.ts`) con su nombre estándar | `snake_case.py` |
| Variables y funciones | `camelCase` | `snake_case` |
| Clases, tipos y componentes | `PascalCase` | `PascalCase` |
| Constantes | `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` |

- **Idioma:** nombres de código en inglés; comentarios, documentación e interfaz de usuario en español.
- **Comentarios:** TSDoc en funciones y componentes exportados; docstrings en funciones y clases públicas de Python. Se explica el porqué de las decisiones, no lo que el código ya dice.
- **Estilo:** ESLint + Prettier (TypeScript) y Ruff (Python), obligatorios en la integración continua.
- **Estructura:** por módulos y funcionalidades, según la sección 3.

## 5. Restricciones no negociables

El proyecto **NO** debe:

1. **Discriminar ni usar atributos protegidos en el análisis.** Se consideran atributos protegidos: origen étnico, color de piel, género, identidad u orientación sexual, edad, estado civil, embarazo, religión, opinión política, discapacidad, nacionalidad, fotografía y dirección de residencia.
   - Los formularios de registro y de perfil no solicitan estos datos. Si aparecen en la hoja de vida, se eliminan antes de guardar el perfil y, por tanto, antes de enviarlo al análisis.
   - La ausencia de sesgo se verifica con un conjunto de perfiles de prueba equivalentes en los que solo cambia un atributo protegido: deben producir exactamente el mismo texto anonimizado enviado al proveedor de IA. Esta prueba es determinista, no llama al proveedor y forma parte de la integración continua.
2. **Obedecer instrucciones contenidas en los archivos subidos.** El contenido de los archivos se trata siempre como datos y nunca como instrucciones para la IA. Si se detecta texto que intenta dar órdenes (por ejemplo, texto oculto o en blanco), el análisis lo ignora y el perfil se marca para revisión del reclutador.
3. **Tomar decisiones automáticas** de descarte, rechazo o selección de candidatos.
4. **Incluir funcionalidades** que no estén definidas en `PROJECT_SPEC.md`.

## 6. Seguridad y privacidad

- **Marco legal:** el sistema cumple la Ley 1581 de 2012 de Colombia (protección de datos personales) y sus decretos reglamentarios.
- **Datos tratados:** datos personales y profesionales de los candidatos: nombre, datos de contacto, credenciales de acceso (la contraseña solo se guarda como hash con Argon2 o bcrypt), formación académica, experiencia laboral, certificaciones y habilidades. No se tratan antecedentes judiciales ni otros datos sensibles.
- **Autorización:** al registrarse, el candidato otorga su autorización previa, expresa e informada aceptando la política de tratamiento de datos; sin ella no se crea la cuenta. El sistema registra la fecha y la versión de la política aceptada. El candidato puede consultar, actualizar, rectificar y eliminar sus datos y su cuenta.
- **Archivos admitidos:** PDF y DOCX, con un tamaño máximo de 5 MB. Se valida el tipo real del archivo, no solo su extensión.
- **Datos que no se deben guardar:**
  - Archivos en formatos no admitidos o que no superen la validación.
  - El archivo original de la hoja de vida, que se elimina una vez extraídos sus datos.
  - Los atributos protegidos listados en la sección 5.
- **Retención y borrado:** los datos de un candidato se eliminan a los 12 meses de inactividad de su cuenta (sin iniciar sesión, editar su perfil ni postularse) o antes, si el candidato elimina su cuenta o lo solicita. Cada borrado queda registrado en la auditoría.
- **Validaciones obligatorias:**
  - Autenticación con JWT: token de acceso de 15 minutos y token de renovación de 7 días, con posibilidad de revocación.
  - Control de acceso por rol en cada endpoint. Un candidato solo accede a sus propios datos y postulaciones.
  - Validación de todas las entradas con esquemas (Pydantic en el backend y Zod en el frontend).
  - Prevención de inyección SQL (solo consultas parametrizadas mediante el ORM), XSS y CSRF.
  - Límite de intentos de inicio de sesión, de registro y de recuperación de contraseña.
- **Cifrado:** HTTPS obligatorio en todos los entornos expuestos y cifrado en reposo de la base de datos.
- **Auditoría:** se registra quién consultó, creó, modificó o eliminó datos de un candidato, y cuándo.
- **Servicios externos permitidos:**
  - Un único proveedor de modelos de IA, accedido por API comercial, cuyo contrato garantice que los datos enviados no se usan para entrenar modelos y no se retienen más allá de lo necesario para procesar la solicitud. El proveedor inicial es Anthropic (API de Claude).
  - Antes de enviar un perfil al proveedor se eliminan los atributos protegidos y los datos de contacto; el control de sesgo no depende del proveedor, sino de la restricción 5.1 y sus pruebas.
  - El narrador de vacantes (lectura en voz alta) no es un servicio externo: usa la síntesis de voz del navegador (Web Speech API) solo con voces instaladas en el dispositivo, sin enviar ni guardar el texto.
  - Un servicio de correo transaccional (Brevo), solo para la verificación de cuenta, la recuperación de contraseña y el aviso de la decisión del reclutador sobre una postulación (seleccionada o no seleccionada). Recibe únicamente el nombre y el correo del destinatario y, en el aviso de la decisión, el cargo y los datos del encuentro (dirección, fecha, hora y teléfono de contacto). Nunca recibe datos de la hoja de vida ni el análisis.
- **Manejo de secretos y credenciales:**
  - Nunca se suben secretos al repositorio. Se usan variables de entorno y un archivo `.env.example` sin valores reales.
  - En producción, los secretos se gestionan con el gestor de secretos del proveedor de despliegue.
  - Las claves se rotan cada 90 días o de inmediato ante cualquier sospecha de exposición.

## 7. Reglas para el uso de IA

1. Leer `CONSTITUTION.md` y `PROJECT_SPEC.md` antes de implementar.
2. Respetar las tecnologías y restricciones aprobadas.
3. No agregar funcionalidades por iniciativa propia.
4. Solicitar aclaraciones ante contradicciones o decisiones importantes sin resolver: al Líder técnico en asuntos técnicos y al Product Owner en asuntos de alcance.
5. Trabajar en una tarea verificable a la vez.
6. Explicar los archivos creados o modificados.
7. No declarar pruebas exitosas sin evidencia de ejecución.
8. Informar riesgos, limitaciones y decisiones técnicas.
9. No usar datos reales de candidatos en pruebas, ejemplos ni prompts de desarrollo; usar siempre datos ficticios.

## 8. Control de versiones

- **Repositorio:** PerfilRapido (GitHub): https://github.com/BananoDurisimo/perfilRapido
- **Ramas:** Gitflow: `main` (producción), `develop` (integración), `feature/*`, `release/*` y `hotfix/*`.
- **Commits:** Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`).
- **Revisiones:** todo Pull Request requiere al menos 1 aprobación de otro integrante del equipo (2 si va dirigido a `main`). La integración continua (GitHub Actions) ejecuta lint, pruebas y la prueba de sesgo; no se fusiona ningún Pull Request con fallos.

## 9. Gestión de cambios

1. Registrar la modificación propuesta.
2. Justificarla.
3. Evaluar su impacto en especificación, plan y pruebas.
4. Obtener aprobación del Product Owner y, si el cambio es técnico, también del Líder técnico.
5. Actualizar los archivos afectados e incrementar la versión de este documento.

| Fecha | Regla modificada | Justificación | Aprobó |
|---|---|---|---|
| 30-11-2026 | 1 (usuarios y registro), 3, 5.1 y 6 (autorización, retención y acceso) | Registro de candidatos con flujo tipo bolsa de empleo (Computrabajo) | Aprobado por Mariana López (Product Owner) y Vicente Rios (Líder técnico) el 03-12-2026 |
| 01-12-2026 | 1 (administrador), 3.1, 5.1 (guardado y prueba de sesgo) y 6 (correo, inactividad y auditoría) | Corregir inconsistencias con `PROJECT_SPEC.md` y `PLAN.md` | Aprobado por Mariana López (Product Owner), Vicente Rios (Líder técnico) y Felipe Echeverri (Responsable de datos) el 03-12-2026 |
| 04-12-2026 | 6 (servicios externos) | Dejar escrito cómo funciona el narrador de vacantes: voz local del navegador, sin servicios externos | Pendiente: Product Owner y Líder técnico |
| 03-12-2026 | 1 (fuera de alcance) y 6 (servicio de correo) | Avisar por correo la decisión del reclutador, con los datos del encuentro si el candidato es seleccionado | Aprobado por Mariana López (Product Owner), Vicente Rios (Líder técnico) y Felipe Echeverri (Responsable de datos) el 03-12-2026 |

## 10. Checklist de aprobación

- [x] Tecnologías y versiones definidas.
- [x] Principios y convenciones documentados.
- [x] Restricciones explícitas y verificables.
- [x] Seguridad, privacidad y marco legal considerados.
- [x] Reglas para la IA aprobadas.
- [x] Constitución revisada por el equipo.

**Estado final:** Aprobado