"use client";

/** Resumen de la oferta: salario, tipo de contrato, tiempo y modalidad (RF-07). */

import { IconoDinero, IconoDocumento, IconoReloj, IconoUbicacion } from "@/components/iconos";
import {
  ETIQUETAS_JORNADA,
  ETIQUETAS_MODALIDAD,
  ETIQUETAS_TIPO_CONTRATO,
  type ResumenOferta as Resumen,
} from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

/** Datos del resumen con su etiqueta; `valor` es null si la vacante no lo tiene. */
export function datosDelResumen(oferta: Resumen) {
  return [
    { titulo: "Salario", Icono: IconoDinero, valor: oferta.salario },
    {
      titulo: "Tipo de contrato",
      Icono: IconoDocumento,
      valor: oferta.tipo_contrato && ETIQUETAS_TIPO_CONTRATO[oferta.tipo_contrato],
    },
    {
      titulo: "Tiempo",
      Icono: IconoReloj,
      valor: oferta.jornada && ETIQUETAS_JORNADA[oferta.jornada],
    },
    {
      titulo: "Modalidad",
      Icono: IconoUbicacion,
      valor: oferta.modalidad && ETIQUETAS_MODALIDAD[oferta.modalidad],
    },
  ];
}

export function ResumenOferta({ oferta }: { oferta: Resumen }) {
  const t = useTexto();
  return (
    <dl className="grid gap-3 sm:grid-cols-2">
      {datosDelResumen(oferta).map(({ titulo, Icono, valor }) => (
        <div
          key={titulo}
          className="flex items-center gap-3 rounded-xl border border-slate-200/70 bg-slate-50 px-3.5 py-3"
        >
          <span className="rounded-lg bg-marca-50 p-2 text-enlace">
            <Icono />
          </span>
          <div className="min-w-0">
            <dt className="text-xs font-medium text-slate-500">{t(titulo)}</dt>
            <dd
              className={`text-sm [overflow-wrap:anywhere] ${valor ? "font-semibold text-tinta" : "text-slate-500"}`}
            >
              {t(valor ?? "No especificado")}
            </dd>
          </div>
        </div>
      ))}
    </dl>
  );
}
