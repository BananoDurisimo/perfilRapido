"use client";

/**
 * Análisis de la postulación para el reclutador (T24: RF-14, RF-15).
 *
 * Es un apoyo: muestra nivel, resumen, habilidades detectadas y la explicación de los
 * criterios, en el idioma de la interfaz. Nunca toma la decisión. El nivel se muestra con
 * texto, no solo con color.
 */

import { useEffect, useEffectEvent, useState } from "react";

import { IconoChispa } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Analisis } from "@/lib/esquemas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export const ETIQUETAS_NIVEL = { alto: "Alta", medio: "Media", bajo: "Baja" } as const;
const ESTILOS_NIVEL = {
  alto: { insignia: "bg-emerald-50 text-emerald-800 ring-emerald-200", punto: "bg-emerald-500" },
  medio: { insignia: "bg-amber-50 text-amber-800 ring-amber-200", punto: "bg-amber-500" },
  bajo: { insignia: "bg-slate-100 text-slate-700 ring-slate-200", punto: "bg-slate-400" },
} as const;

export function NivelCoincidencia({ nivel }: { nivel: keyof typeof ETIQUETAS_NIVEL }) {
  const t = useTexto();
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium whitespace-nowrap ring-1 ring-inset ${ESTILOS_NIVEL[nivel].insignia}`}
    >
      <span
        aria-hidden="true"
        className={`h-1.5 w-1.5 rounded-full ${ESTILOS_NIVEL[nivel].punto}`}
      />
      <span>{t(`Coincidencia ${ETIQUETAS_NIVEL[nivel].toLowerCase()}`)}</span>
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
  const t = useTexto();
  const [error, setError] = useState<string | null>(null);
  const [reintentando, setReintentando] = useState(false);
  const idioma = useIdioma();
  // Fecha del análisis cuya traducción falló: se muestra en español y no se insiste.
  const [sinTraducir, setSinTraducir] = useState<string | null>(null);

  const completado = analisis?.estado === "completado";
  const ingles = idioma === "en" ? (analisis?.traduccion_en ?? null) : null;
  const faltaTraducir = idioma === "en" && completado && !ingles;
  const traduciendo = faltaTraducir && sinTraducir !== analisis.fecha_actualizacion;
  const textos = ingles ?? analisis;

  const recibir = useEffectEvent((traducido: Analisis) => onCambio(traducido));
  const fallar = useEffectEvent(() => setSinTraducir(analisis?.fecha_actualizacion ?? null));

  // Los análisis anteriores se guardaron solo en español: se traducen al verlos en inglés.
  useEffect(() => {
    if (!traduciendo) return;
    const control = new AbortController();
    api<Analisis>(`/reclutador/postulaciones/${postulacionId}/analisis/traduccion`, {
      metodo: "POST",
      señal: control.signal,
    })
      .then((traducido) => {
        if (control.signal.aborted) return;
        if (traducido.traduccion_en) recibir(traducido);
        else fallar();
      })
      .catch(() => {
        if (!control.signal.aborted) fallar();
      });
    return () => control.abort();
  }, [traduciendo, postulacionId]);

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
      className="entrada rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]"
    >
      <h2 id="titulo-analisis" className="flex items-center gap-2 text-lg font-semibold text-tinta">
        <IconoChispa className="h-5 w-5 text-marca-500" />
        {t("Análisis del perfil")}
      </h2>
      <p className="mt-1 text-xs text-slate-500">
        {t("Generado con IA sobre el perfil anonimizado. Es un apoyo: la decisión es suya.")}
      </p>
      <div className="mt-4 flex flex-col gap-4">
        {error && <Aviso tipo="error">{error}</Aviso>}
        {(!analisis ||
          analisis.estado === "pendiente" ||
          analisis.estado === "en_procesamiento") && (
          <Aviso tipo="info">
            {t("El análisis está en proceso. Esta página se actualiza sola.")}
          </Aviso>
        )}
        {analisis?.estado === "error" && (
          <Aviso tipo="error">{t("El análisis no se pudo completar. Puede reintentarlo.")}</Aviso>
        )}
        {analisis?.estado === "completado" && analisis.nivel_coincidencia && (
          <>
            <div className="flex flex-wrap items-center gap-3">
              <NivelCoincidencia nivel={analisis.nivel_coincidencia} />
              {traduciendo && (
                <span
                  role="status"
                  className="inline-flex items-center gap-2 text-xs text-slate-500"
                >
                  <Spinner className="h-3.5 w-3.5" />
                  {t("Traduciendo el análisis…")}
                </span>
              )}
            </div>
            {faltaTraducir && !traduciendo && (
              <Aviso tipo="info">
                {t("No se pudo traducir el análisis. Se muestra en español.")}
              </Aviso>
            )}
            <div>
              <h3 className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                {t("Resumen de hoja de vida")}
              </h3>
              <p className="mt-1 leading-relaxed whitespace-pre-line text-slate-800">
                {textos?.resumen}
              </p>
            </div>
            <div>
              <h3 className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                {t("Habilidades detectadas")}
              </h3>
              {textos?.habilidades_detectadas.length === 0 && (
                <p className="mt-1 text-slate-800">{t("Ninguna relevante para esta vacante.")}</p>
              )}
              <ul className="mt-2 flex flex-wrap gap-1.5">
                {textos?.habilidades_detectadas.map((h) => (
                  <li
                    key={h}
                    className="rounded-md bg-marca-50 px-2 py-0.5 text-xs font-medium text-enlace-fuerte"
                  >
                    {h}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h3 className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                {t("Explicación de los criterios")}
              </h3>
              <p className="mt-1 leading-relaxed whitespace-pre-line text-slate-800">
                {textos?.explicacion}
              </p>
            </div>
          </>
        )}
        {analisis?.reintentable && analisis.estado === "error" && (
          <Boton onClick={reintentar} disabled={reintentando} className="self-start">
            {reintentando && <Spinner />}
            <TextoFijo>{reintentando ? "Reintentando…" : "Reintentar análisis"}</TextoFijo>
          </Boton>
        )}
      </div>
    </section>
  );
}
