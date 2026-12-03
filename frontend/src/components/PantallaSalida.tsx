"use client";

/** Cortina que acompaña el cierre de sesión hasta que aparece la siguiente página. */

import { Marca } from "@/components/iconos";
import { useTexto } from "@/lib/useTexto";

export function PantallaSalida() {
  const t = useTexto();
  return (
    <div
      role="status"
      className="cortina fixed inset-0 z-50 flex flex-col items-center justify-center gap-5 bg-fondo/95 backdrop-blur-md"
    >
      <Marca className="cortina-marca h-16 w-16" />
      <p className="font-titulos text-lg font-semibold text-tinta">{t("Cerrando sesión…")}</p>
      <span aria-hidden="true" className="block h-1 w-40 overflow-hidden rounded-full bg-slate-200">
        <span className="cortina-barra block h-full rounded-full bg-marca-600" />
      </span>
    </div>
  );
}
