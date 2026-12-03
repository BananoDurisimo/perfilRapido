# vacancies

- Página de inicio: carrusel público con máximo 5 vacantes recientes (`GET /vacantes/destacadas`); cada una lleva al registro o, con sesión de candidato, a la vacante.
- Candidato (T21): listado ordenado por afinidad con búsqueda en vivo a la izquierda y, a la derecha, la información completa con el botón de postulación. En el celular se ve una cosa a la vez. `EscucharVacante` lee en voz alta la vacante que se está viendo, solo con voces del dispositivo (`lib/lectura.ts`).
- Reclutador (T23): dashboard (`GET /reclutador/resumen` y `GET /reclutador/postulaciones`) con los grupos de análisis, listado con filtro por estado, formulario con requisitos y acciones de publicar, cerrar y eliminar borradores.
