"use client";

import { IconoChispa } from "@/components/iconos";
import { useTexto } from "@/lib/useTexto";

/** Marca de las ofertas que se parecen al perfil del candidato (RF-07). */
export function InsigniaRecomendada() {
  const t = useTexto();
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-xs font-semibold text-emerald-800 ring-1 ring-emerald-200 ring-inset">
      <IconoChispa className="h-3.5 w-3.5" />
      {t("Recomendada para su perfil")}
    </span>
  );
}
