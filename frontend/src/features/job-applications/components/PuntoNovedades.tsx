"use client";

/** Punto del menú: hay postulaciones que cambiaron de estado (RF-12). */

import { useEffect } from "react";

import { consultarNovedades, useNovedades } from "@/features/job-applications/novedades";
import { useTexto } from "@/lib/useTexto";

const INTERVALO_MS = 60_000;

export function PuntoNovedades({ ruta }: { ruta: string }) {
  const t = useTexto();
  const cantidad = useNovedades();

  useEffect(() => {
    const control = new AbortController();
    const consultar = () => {
      if (document.visibilityState === "visible") consultarNovedades(control.signal);
    };
    consultar();
    const intervalo = setInterval(consultar, INTERVALO_MS);
    document.addEventListener("visibilitychange", consultar);
    return () => {
      control.abort();
      clearInterval(intervalo);
      document.removeEventListener("visibilitychange", consultar);
    };
  }, [ruta]);

  if (cantidad === 0) return null;
  return (
    <span className="absolute top-1 right-1 flex h-2.5 w-2.5 animate-aparecer-suave">
      <span
        aria-hidden="true"
        className="absolute inline-flex h-full w-full animate-ping rounded-full bg-red-400 opacity-75"
      />
      <span
        aria-hidden="true"
        className="relative inline-flex h-2.5 w-2.5 rounded-full bg-red-500 ring-2 ring-superficie"
      />
      <span className="sr-only">
        {cantidad === 1
          ? t("1 postulación cambió de estado")
          : t("{cantidad} postulaciones cambiaron de estado", { cantidad })}
      </span>
    </span>
  );
}
