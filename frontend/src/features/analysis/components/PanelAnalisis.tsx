"use client";

/**
 * Análisis de la postulación para el reclutador (T24: RF-14, RF-15).
 *
 * Es un apoyo: muestra nivel, resumen, habilidades detectadas y la explicación de los
 * criterios. Nunca toma la decisión. El nivel se muestra con texto, no solo con color.
 */

import { useState } from "react";

import { Aviso, Boton } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Analisis } from "@/lib/esquemas";

export const ETIQUETAS_NIVEL = { alto: "Alta", medio: "Media", bajo: "Baja" } as const;
const ESTILOS_NIVEL = {
  alto: "bg-green-100 text-green-900 border-green-300",
  medio: "bg-amber-100 text-amber-900 border-amber-300",
  bajo: "bg-slate-100 text-slate-800 border-slate-300",
} as const;

export function NivelCoincidencia({ nivel }: { nivel: keyof typeof ETIQUETAS_NIVEL }) {
  return (
    <span className={`rounded border px-2 py-0.5 text-sm font-medium ${ESTILOS_NIVEL[nivel]}`}>
      Coincidencia {ETIQUETAS_NIVEL[nivel].toLowerCase()}
    </span>
  );
}

export function PanelAnalisis({
  postulacionId,
  analisis,
  onCambio,
}: {
  postulacionId: number;
  analisis: Analisis | null;
  onCambio: (analisis: Analisis) => void;
}) {
  const [error, setError] = useState<string | null>(null);
  const [reintentando, setReintentando] = useState(false);

  async function reintentar() {
    setReintentando(true);
    setError(null);
    try {
      onCambio(
        await api<Analisis>(`/reclutador/postulaciones/${postulacionId}/analisis/reintentar`, {
          metodo: "POST",
        }),
      );
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setReintentando(false);
    }
  }

  return (
    <section
      aria-labelledby="titulo-analisis"
      className="rounded-lg border border-slate-200 bg-white p-5"
    >
      <h2 id="titulo-analisis" className="text-lg font-semibold">
        Análisis del perfil
      </h2>
      <p className="mt-1 text-xs text-slate-500">
        Generado con IA sobre el perfil anonimizado. Es un apoyo: la decisión es suya.
      </p>
      <div className="mt-4 flex flex-col gap-3">
        {error && <Aviso tipo="error">{error}</Aviso>}
        {(!analisis ||
          analisis.estado === "pendiente" ||
          analisis.estado === "en_procesamiento") && (
          <Aviso tipo="info">El análisis está en proceso. Esta página se actualiza sola.</Aviso>
        )}
        {analisis?.estado === "error" && (
          <Aviso tipo="error">El análisis no se pudo completar. Puede reintentarlo.</Aviso>
        )}
        {analisis?.estado === "completado" && analisis.nivel_coincidencia && (
          <>
            <div>
              <NivelCoincidencia nivel={analisis.nivel_coincidencia} />
            </div>
            <div>
              <h3 className="text-sm font-medium text-slate-500">Resumen</h3>
              <p className="whitespace-pre-line">{analisis.resumen}</p>
            </div>
            <div>
              <h3 className="text-sm font-medium text-slate-500">Habilidades detectadas</h3>
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {analisis.habilidades_detectadas.map((h) => (
                  <li key={h} className="rounded bg-slate-100 px-2 py-0.5 text-sm">
                    {h}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="text-sm font-medium text-slate-500">Explicación de los criterios</h3>
              <p className="whitespace-pre-line">{analisis.explicacion}</p>
            </div>
          </>
        )}
        {analisis?.reintentable && analisis.estado === "error" && (
          <Boton onClick={reintentar} disabled={reintentando} className="self-start">
            {reintentando ? "Reintentando…" : "Reintentar análisis"}
          </Boton>
        )}
      </div>
    </section>
  );
}
