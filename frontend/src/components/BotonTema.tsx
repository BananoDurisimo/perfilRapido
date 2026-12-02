"use client";

/** Botón para alternar entre el tema claro y el oscuro. */

import { useSyncExternalStore } from "react";

import { IconoLuna, IconoSol } from "@/components/iconos";
import { cambiarTema, suscribirTema, temaActual, type Tema } from "@/lib/tema";
import { useTexto } from "@/lib/useTexto";

export function BotonTema() {
  const t = useTexto();
  // El servidor no conoce el tema: se hidrata como "claro" y luego se corrige.
  const tema = useSyncExternalStore<Tema>(suscribirTema, temaActual, () => "claro");
  const siguiente = tema === "oscuro" ? "claro" : "oscuro";
  const etiqueta = t(siguiente === "oscuro" ? "Cambiar a tema oscuro" : "Cambiar a tema claro");

  return (
    <button
      type="button"
      onClick={() => cambiarTema(siguiente)}
      aria-label={etiqueta}
      title={etiqueta}
      className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-superficie text-slate-600 transition-colors duration-200 hover:border-marca-300 hover:bg-marca-50 hover:text-enlace sm:h-10 sm:w-10"
    >
      {/* El ícono depende del CSS, no del estado: así es correcto antes de hidratar. */}
      <IconoLuna className="h-5 w-5 dark:hidden" />
      <IconoSol className="hidden h-5 w-5 dark:block" />
    </button>
  );
}
