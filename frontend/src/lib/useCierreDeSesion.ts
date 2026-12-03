"use client";

import { useRouter } from "next/navigation";

import { cerrarSesion } from "@/lib/api";
import { esperar, movimientoReducido } from "@/lib/transicion";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";

const DURACION_MINIMA_MS = 700;

/** Cierra la sesión y lleva a `destino`; `saliendo` indica que debe verse la cortina. */
export function useCierreDeSesion(destino: string) {
  const router = useRouter();
  const [saliendo, setSaliendo] = useEstadoDeEnvio(false);

  async function salir() {
    setSaliendo(true);
    try {
      await Promise.all([
        cerrarSesion(),
        movimientoReducido() ? null : esperar(DURACION_MINIMA_MS),
      ]);
    } catch {
      setSaliendo(false); // Sin conexión: la sesión sigue abierta.
      return;
    }
    router.replace(destino);
    router.refresh();
    // Si el destino es esta misma página, no hay cambio de pantalla que quite la cortina.
    if (window.location.pathname === destino) setSaliendo(false);
  }

  return { saliendo, salir };
}
