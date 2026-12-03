"use client";

/** Botón para cambiar el idioma de toda la interfaz (español o inglés). */

import { cambiarIdioma } from "@/lib/idioma";
import { transicionar } from "@/lib/transicion";
import { useIdioma, useTexto } from "@/lib/useTexto";

export function BotonIdioma() {
  const t = useTexto();
  const enIngles = useIdioma() === "en";
  // La etiqueta va en el idioma de destino: la entiende quien lo necesita.
  const etiqueta = enIngles ? "Cambiar a español" : "Switch to English";

  return (
    <button
      type="button"
      onClick={() => transicionar(() => cambiarIdioma(enIngles ? "es" : "en"), "idioma")}
      aria-label={etiqueta}
      title={etiqueta}
      lang={enIngles ? "es" : "en"}
      className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border border-slate-200 bg-superficie text-sm font-semibold text-slate-600 transition-all duration-200 hover:border-marca-300 hover:bg-marca-50 hover:text-enlace active:scale-95 sm:h-10 sm:w-10"
    >
      <span aria-hidden="true">{enIngles ? t("ES") : t("EN")}</span>
    </button>
  );
}
