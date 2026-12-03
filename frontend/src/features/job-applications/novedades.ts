"use client";

/**
 * Cantidad de postulaciones del candidato que cambiaron de estado y no ha visto (RF-12).
 * La comparten el punto del menú y la página "Mis postulaciones".
 */

import { useSyncExternalStore } from "react";

import { api } from "@/lib/api";

let cantidad = 0;
const suscriptores = new Set<() => void>();

function publicar(nueva: number) {
  if (nueva === cantidad) return;
  cantidad = nueva;
  for (const avisar of suscriptores) avisar();
}

export async function consultarNovedades(señal?: AbortSignal): Promise<void> {
  try {
    const datos = await api<{ cantidad: number }>("/candidato/postulaciones/novedades", { señal });
    publicar(datos.cantidad);
  } catch {
    // El aviso es secundario: si falla, se vuelve a intentar en la siguiente consulta.
  }
}

export async function marcarNovedadesVistas(ids: number[]): Promise<void> {
  try {
    await api("/candidato/postulaciones/novedades/vistas", { metodo: "POST", cuerpo: { ids } });
  } catch {
    return;
  }
  await consultarNovedades();
}

export function useNovedades(): number {
  return useSyncExternalStore(
    (avisar) => {
      suscriptores.add(avisar);
      return () => suscriptores.delete(avisar);
    },
    () => cantidad,
    () => 0,
  );
}
