"use client";

import { useEffect, useState } from "react";

import { api, mensajeDeError } from "@/lib/api";

/**
 * Carga datos de la API al montar el componente y cada vez que cambia la ruta. Cancela la
 * petición anterior y no muestra el error de una petición cancelada.
 *
 * `datos` es null mientras carga. `setDatos` permite actualizar la lista localmente (por
 * ejemplo, al cambiar el estado de una postulación) sin volver a pedirla.
 */
export function useConsulta<T>(ruta: string) {
  const [datos, setDatos] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    api<T>(ruta, { señal: control.signal })
      .then((respuesta) => {
        setDatos(respuesta);
        setError(null);
      })
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [ruta]);

  return { datos, setDatos, error };
}
