# Matriz de pruebas — PerfilRápido

> **Tarea:** T28 · **Fecha:** 01-12-2026 · **Fuente:** `PROJECT_SPEC.md` secciones 19 y 20
> Todas las pruebas usan datos ficticios y no llaman a Claude ni a Brevo reales.

## 1. Cómo se ejecutan

| Conjunto | Comando | Dónde corre |
|---|---|---|
| Backend: unitarias e integración (PostgreSQL 16) | `pytest tests/unit tests/integration --cov=app/application --cov-fail-under=70` (en `backend/`) | Trabajo **Backend** de la CI; en local las de integración se omiten sin `DATABASE_URL` |
| Prueba de sesgo | `pytest tests/bias` (en `backend/`) | Trabajo **Prueba de sesgo** (obligatorio en cada PR) |
| Frontend: componentes | `npm test` (Vitest + React Testing Library, en `frontend/`) | Trabajo **Frontend** |
| Extremo a extremo | `npm run test:e2e` (Playwright, en `frontend/`) | Trabajo **E2E (Playwright)**, con el reporte HTML como artefacto |

## 2. Casos de prueba (CP-01 a CP-18)

| CP | Requisito | Escenario | Resultado esperado | Pruebas | Resultado |
|---|---|---|---|---|---|
| CP-01 | RF-01 | Registro con datos válidos | Cuenta pendiente y correo enviado | `backend/tests/unit/test_registro.py::test_cp01_*`, `tests/integration/test_api_registro.py::test_cp01_registro_valido`, `frontend/src/features/auth/auth.test.tsx` ("registra y pide revisar el correo"), E2E paso 3 | Aprobado |
| CP-02 | RF-01 | Registro sin aceptar la política | Cuenta no creada | `test_registro.py::test_cp02_*`, `test_api_registro.py::test_cp02_*`, `auth.test.tsx` ("no envía el formulario sin aceptar la política") | Aprobado |
| CP-03 | RF-02 | Ingreso sin verificar el correo | Acceso denegado | `test_registro.py::test_cp03_*`, `test_sesion.py::test_cp03_*`, `test_api_sesion.py::test_cp03_*`, `auth.test.tsx`, E2E paso 3 | Aprobado |
| CP-04 | RF-03 | Contraseña incorrecta | Acceso denegado | `test_sesion.py::test_cp04_*`, `test_api_sesion.py::test_cp04_*`, `auth.test.tsx` | Aprobado |
| CP-05 | RF-04 | Restablecer con enlace válido | Contraseña actualizada | `test_recuperacion.py::test_cp05_*`, `test_api_sesion.py::test_cp05_*` | Aprobado |
| CP-06 | RF-06 | Publicar una vacante | Visible para candidatos | `test_vacantes.py::test_cp06_*`, `test_api_vacantes.py::test_cp06_*`, E2E paso 2 | Aprobado |
| CP-07 | RF-08 | Archivo no permitido o mayor a 5 MB | Rechazado | `test_carga_hoja_de_vida.py::test_cp07_*` (renombrado, otro formato, vacío, > 5 MB), `test_api_candidatos.py::test_cp07_*`, `perfil-candidato.test.tsx` | Aprobado |
| CP-08 | RF-09 | Hoja de vida válida con atributos protegidos | Sin atributos protegidos y archivo eliminado | `test_extraccion.py::test_cp08_*` (incluye que no se escribe en disco), `test_api_candidatos.py::test_cp08_y_cp15_*` y `test_ninguna_tabla_guarda_archivos`, E2E paso 4 | Aprobado |
| CP-09 | RF-11 | Postularse dos veces | Segunda rechazada | `test_postulaciones.py::test_cp09_*`, `test_api_postulaciones.py::test_cp09_*`, `vacantes-candidato.test.tsx`, E2E paso 4 | Aprobado |
| CP-10 | RF-12 | Consultar postulaciones ajenas | Acceso denegado | `test_postulaciones.py::test_cp10_*`, `test_api_postulaciones.py::test_cp10_*`, `test_seguridad.py::test_un_candidato_no_accede_a_recursos_de_otro` | Aprobado |
| CP-11 | RF-13 | Enviar perfil a Claude | Sin contacto ni atributos protegidos | `test_anonimizador.py::test_cp11_*`, `test_analisis.py::test_el_mensaje_va_anonimizado_y_delimitado`, `tests/bias/`, `test_privacidad.py` | Aprobado |
| CP-12 | RF-15 | Candidato cambia un estado | Acceso denegado | `test_api_postulaciones.py::test_cp12_*`, `test_seguridad.py::test_cada_rol_entra_solo_a_sus_endpoints` | Aprobado |
| CP-13 | RF-16 | Candidato elimina su cuenta | Datos eliminados y auditados | `test_perfil.py::test_cp13_*`, `test_api_candidatos.py::test_cp13_*`, `perfil-candidato.test.tsx` | Aprobado |
| CP-14 | RF-17 | Reclutador consulta un perfil | Operación en auditoría | `test_auditoria.py::test_cp14_*`, E2E paso 6 | Aprobado |
| CP-15 | RF-09 | Texto oculto o en blanco | Marcado para revisión y excluido | `test_extraccion.py::test_cp15_*` (PDF: blanco, diminuto, fuera de página; DOCX: oculto, blanco, diminuto), `test_api_candidatos.py::test_cp08_y_cp15_*` | Aprobado |
| CP-16 | RNF-01 | Postulación con Claude simulado | < 2 s, sin esperar el análisis | `test_analisis_segundo_plano.py::test_cp16_*` (servidor Uvicorn real y Claude simulado que tarda 3 s) | Aprobado |
| CP-17 | RF-15 | Seleccionar o no seleccionar a un candidato | Correo con la decisión; si falla, el estado no cambia | `test_postulaciones.py::test_al_seleccionar_*`, `::test_al_no_seleccionar_*`, `::test_si_falla_el_correo_*`, `test_api_postulaciones.py::test_la_decision_del_reclutador_se_avisa_por_correo`, `test_brevo.py`, `postulaciones-reclutador.test.tsx`, E2E paso 5 | Aprobado |
| CP-18 | RF-07 | Escuchar una vacante | Se lee solo esa vacante, sin datos vacíos, con voz local y controles accesibles | `escuchar-vacante.test.tsx` | Aprobado |

## 3. Criterios de aceptación (CA-01 a CA-13)

| CA | Criterio | Evidencia | Estado |
|---|---|---|---|
| CA-01 | Cuenta solo con la política aceptada, fecha y versión registradas, sin ingreso hasta verificar | CP-01, CP-02, CP-03; `test_registro.py::test_cp01_registra_la_autorizacion_con_la_version_de_la_politica` | Cumplido |
| CA-02 | Ingreso según el rol y restablecimiento con enlace de un solo uso | `test_sesion.py::test_cada_rol_recibe_un_token_con_su_rol`, `sesion.test.ts` (protección de rutas), CP-05, `test_recuperacion.py::test_el_enlace_no_se_puede_reutilizar` | Cumplido |
| CA-03 | El administrador crea usuarios internos con rol; el reclutador registra y publica vacantes | `test_api_admin.py::test_el_administrador_crea_un_reclutador_que_ingresa_con_su_rol`, CP-06, E2E pasos 1 y 2 | Cumplido |
| CA-04 | PDF y DOCX hasta 5 MB, rechazo del resto y archivo eliminado | CP-07, CP-08 | Cumplido |
| CA-05 | Postulación a vacante publicada sin repetir | CP-09, `test_postulaciones.py::test_no_se_postula_a_una_vacante_no_publicada_o_inexistente` | Cumplido |
| CA-06 | Sin atributos protegidos ni contacto antes de Claude | CP-11 | Cumplido |
| CA-07 | Nivel alto, medio o bajo con explicación | `test_analisis.py`, `test_analisis_segundo_plano.py::test_el_analisis_se_completa_y_el_reclutador_lo_revisa`, `postulaciones-reclutador.test.tsx`, E2E paso 5 | Cumplido |
| CA-08 | El candidato ve sus estados sin análisis ni datos ajenos | CP-10, `test_api_postulaciones.py` (salida sin análisis), `perfil-candidato.test.tsx` (RF-12), E2E paso 4 | Cumplido |
| CA-09 | Solo el reclutador cambia estados; sin decisiones automáticas | CP-12, `postulaciones-reclutador.test.tsx` ("cambia el estado solo cuando el reclutador lo guarda"); el análisis nunca cambia el estado | Cumplido |
| CA-10 | Operaciones sobre datos de candidatos en auditoría | CP-14, `test_auditoria.py`, `test_api_postulaciones.py` (creación y modificación auditadas) | Cumplido |
| CA-11 | Borrado al eliminar la cuenta, por solicitud o a los 12 meses de inactividad | CP-13, `test_borrado_inactividad.py`, `test_auditoria.py::test_borrado_por_inactividad_de_mas_de_12_meses` | Cumplido |
| CA-12 | Mismo texto enviado a Claude para perfiles que solo cambian un atributo protegido | `tests/bias/test_sesgo.py` y `tests/bias/test_sesgo_mensaje.py` (16 pares, mensaje completo) | Cumplido |
| CA-13 | Texto oculto marcado para revisión y excluido del análisis | CP-15 | Cumplido |

## 4. Casos de error (PROJECT_SPEC.md sección 18)

| Situación | Pruebas |
|---|---|
| Credenciales incorrectas | CP-04 |
| Sin permisos o datos ajenos | CP-10, CP-12, `test_api_admin.py::test_solo_el_administrador_accede`, `test_api_vacantes.py::test_un_reclutador_no_ve_las_vacantes_de_otro` |
| Correo ya registrado o política no aceptada | `test_api_registro.py::test_correo_duplicado`, CP-02 |
| Cuenta no verificada | CP-03 |
| Enlace vencido o usado | `test_registro.py::test_el_enlace_vencido_*`, `test_recuperacion.py::test_el_enlace_vence_en_una_hora` |
| Demasiados intentos | `test_api_sesion.py::test_limite_de_intentos_*`, `test_seguridad.py` (límite) |
| Archivo no permitido, grande o dañado | CP-07, `test_extraccion.py::test_un_pdf_danado_se_rechaza` |
| Texto oculto o en blanco | CP-15 |
| Postulación duplicada, sin hoja de vida o vacante no publicada | CP-09, `test_api_postulaciones.py::test_sin_hoja_de_vida_no_se_postula`, `vacantes-candidato.test.tsx` |
| Error con Claude o con el correo | `test_analisis.py::test_una_respuesta_invalida_deja_el_analisis_con_error`, `test_analisis_segundo_plano.py::test_un_analisis_con_error_se_puede_reintentar`, `test_registro.py::test_si_falla_el_correo_*` |
| Error de base de datos o inesperado | `test_errores.py::test_error_inesperado_no_expone_trazas_ni_datos_personales` |
| Token vencido | `sesion.test.ts` (renovación), `test_seguridad.py::test_jwt_vencido_es_rechazado` |

## 5. Cobertura de los casos de uso (RNF-07)

Medida con `pytest-cov` sobre `app/application`. Con solo las pruebas unitarias (sin PostgreSQL), el 01-12-2026:

| Módulo | Cobertura |
|---|---|
| `analysis/analizar.py` | 76 % |
| `analysis/mensaje.py` | 100 % |
| `audit/` | 90 % a 100 % |
| `candidates/` | 93 % a 100 % |
| `job_applications/postulaciones.py` | 84 % |
| `users/` | 95 % a 99 % |
| `vacancies/gestion.py` | 100 % |
| **Total** | **94 %** |

La CI exige un mínimo de 70 % (`--cov-fail-under=70`) con las pruebas unitarias y de integración. En la CI del PR #28 (221 pruebas con PostgreSQL) la cobertura fue **98 %**: https://github.com/BananoDurisimo/perfilRapido/actions/runs/46757994281

## 6. Defectos encontrados y corregidos

Ver `TASKS.md` sección 9.
