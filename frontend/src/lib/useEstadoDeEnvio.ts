"use client";

import { useEffect, useState } from "react";

/**
 * Estado de "enviando…" que vuelve a su valor inicial al regresar a la página.
 *
 * Tras un envío correcto la pantalla navega a otra ruta sin apagar el indicador (así
 * el botón sigue deshabilitado mientras carga la siguiente). Pero Next.js conserva
 * las pantallas visitadas (con <Activity> de React) y el navegador puede restaurarlas
 * desde su caché al pulsar "Atrás": sin este reinicio el botón quedaría en
 * "Ingresando…" para siempre.
 *
 * - Al ocultarse la pantalla (o desmontarse) se ejecuta la limpieza del efecto y el
 *   estado vuelve al inicial.
 * - Si el navegador la restaura desde su caché (evento pageshow con persisted), también.
 */
export function useEstadoDeEnvio<T>(inicial: T) {
  const [valor, setValor] = useState<T>(inicial);

  useEffect(() => {
    const reiniciar = () => setValor(inicial);
    const alMostrar = (evento: PageTransitionEvent) => {
      if (evento.persisted) reiniciar();
    };
    window.addEventListener("pageshow", alMostrar);
    return () => {
      window.removeEventListener("pageshow", alMostrar);
      reiniciar();
    };
  }, [inicial]);

  return [valor, setValor] as const;
}
