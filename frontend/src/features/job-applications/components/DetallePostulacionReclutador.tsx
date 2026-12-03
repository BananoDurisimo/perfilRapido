"use client";

/**
 * Revisión de una postulación por el reclutador (T24: RF-14, RF-15).
 *
 * Muestra el perfil, la marca de revisión y el análisis, y permite cambiar el estado de
 * forma manual. Ninguna acción es automática (Constitución 5.3). Mientras el análisis
 * está en proceso, la página lo consulta cada pocos segundos.
 */

import { useParams } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, ESTILO_FILTRO, Esqueleto, Spinner, Volver } from "@/components/ui";
import { InsigniaPostulacion } from "@/components/insignias";
import { PanelAnalisis } from "@/features/analysis/components/PanelAnalisis";
import {
  AVISO_DECISION,
  DialogoDecision,
  esDecision,
  type Decision,
} from "@/features/job-applications/components/DialogoDecision";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type DetallePostulacion,
  type EstadoPostulacion,
} from "@/lib/esquemas";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export const INTERVALO_CONSULTA_MS = 5000;
const MAXIMO_CONSULTAS = 24; // Dos minutos.

function Dato({ titulo, valor }: { titulo: string; valor: string | null }) {
  const t = useTexto();
  return (
    <div className="border-b border-slate-100 pb-3 last:border-0 last:pb-0">
      <dt className="text-xs font-medium tracking-wide text-slate-500 uppercase">{titulo}</dt>
      <dd
        className={`mt-1 whitespace-pre-line [overflow-wrap:anywhere] ${valor ? "text-slate-800" : "text-slate-500 italic"}`}
      >
        {valor || t("No registrado")}
      </dd>
    </div>
  );
}

export function DetallePostulacionReclutador() {
  const t = useTexto();
  const idioma = useIdioma();
  const id = Number(useParams<{ id: string }>().id);
  const [detalle, setDetalle] = useState<DetallePostulacion | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [mensajeEstado, setMensajeEstado] = useState<{
    tipo: "exito" | "error";
    texto: string;
  } | null>(null);
  const [guardando, setGuardando] = useState(false);
  const [consultas, setConsultas] = useState(0);
  const [decision, setDecision] = useState<Decision | null>(null);
  // Al cancelar una decisión el selector vuelve al estado guardado.
  const [cancelaciones, setCancelaciones] = useState(0);

  const cargar = useCallback(
    () =>
      api<DetallePostulacion>(`/reclutador/postulaciones/${id}`)
        .then(setDetalle)
        .catch((e) => setError(mensajeDeError(e))),
    [id],
  );

  useEffect(() => {
    cargar();
  }, [cargar]);

  const enProceso =
    !detalle?.analisis ||
    detalle.analisis.estado === "pendiente" ||
    detalle.analisis.estado === "en_procesamiento";

  useEffect(() => {
    if (!detalle || !enProceso || consultas >= MAXIMO_CONSULTAS) return;
    const temporizador = setTimeout(() => {
      setConsultas((n) => n + 1);
      cargar();
    }, INTERVALO_CONSULTA_MS);
    return () => clearTimeout(temporizador);
  }, [detalle, enProceso, consultas, cargar]);

  async function cambiarEstado(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const estado = new FormData(evento.currentTarget).get("estado") as EstadoPostulacion;
    setMensajeEstado(null);
    if (esDecision(estado) && estado !== detalle?.estado) {
      setDecision(estado);
      return;
    }
    setGuardando(true);
    try {
      await api(`/reclutador/postulaciones/${id}/estado`, { metodo: "PUT", cuerpo: { estado } });
      setDetalle((actual) => (actual ? { ...actual, estado } : actual));
      setMensajeEstado({ tipo: "exito", texto: "Estado actualizado." });
    } catch (e) {
      setMensajeEstado({ tipo: "error", texto: mensajeDeError(e) });
    } finally {
      setGuardando(false);
    }
  }

  if (error) return <Aviso tipo="error">{error}</Aviso>;
  if (!detalle) return <Esqueleto filas={3} />;

  return (
    <div className="flex flex-col gap-5">
      <Volver href={`/reclutador/vacantes/${detalle.vacante_id}/postulaciones`}>
        {t("Volver a las postulaciones")}
      </Volver>
      <div className="flex flex-wrap items-center gap-4">
        <span
          aria-hidden="true"
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-marca-500 to-marca-800 text-lg font-semibold text-white shadow-sm"
        >
          {detalle.nombre_candidato.trim().charAt(0).toUpperCase() || "?"}
        </span>
        <div className="min-w-0 flex-1 break-words">
          <h1 className="text-2xl font-semibold tracking-tight text-tinta">
            {detalle.nombre_candidato}
          </h1>
          <p className="text-sm text-slate-600">
            {t("Postulación a {cargo}", { cargo: cargoEnIdioma(detalle, idioma) })}
          </p>
        </div>
        <InsigniaPostulacion estado={detalle.estado} />
      </div>

      {detalle.requiere_revision && (
        <Aviso tipo="info">
          {t(
            "La hoja de vida tenía texto oculto o instrucciones para la IA. Se excluyeron del análisis; revise el perfil con atención.",
          )}
        </Aviso>
      )}

      <form
        onSubmit={cambiarEstado}
        className="entrada flex flex-wrap items-end gap-3 rounded-xl border border-slate-200 bg-superficie p-5 shadow-xs"
      >
        <div className="flex w-full flex-col gap-1.5 sm:w-auto">
          <label htmlFor="estado" className="text-sm font-medium text-slate-700">
            {t("Estado de la postulación")}
          </label>
          <select
            id="estado"
            name="estado"
            defaultValue={detalle.estado}
            key={`${detalle.estado}-${cancelaciones}`}
            className={ESTILO_FILTRO}
          >
            {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {t(texto)}
              </option>
            ))}
          </select>
        </div>
        <Boton type="submit" disabled={guardando} className="w-full sm:w-auto">
          {guardando && <Spinner />}
          <TextoFijo>{guardando ? "Guardando…" : "Guardar estado"}</TextoFijo>
        </Boton>
        {mensajeEstado && (
          <div className="w-full">
            <Aviso tipo={mensajeEstado.tipo}>{mensajeEstado.texto}</Aviso>
          </div>
        )}
      </form>

      {decision && (
        <DialogoDecision
          postulacionId={detalle.id}
          nombre={detalle.nombre_candidato}
          decision={decision}
          onCerrar={() => {
            setDecision(null);
            setCancelaciones((n) => n + 1);
          }}
          onGuardado={() => {
            setDecision(null);
            setDetalle({ ...detalle, estado: decision });
            setMensajeEstado({ tipo: "exito", texto: AVISO_DECISION });
          }}
        />
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        <PanelAnalisis
          postulacionId={detalle.id}
          analisis={detalle.analisis}
          onCambio={(analisis) => {
            setConsultas(0);
            setDetalle((actual) => (actual ? { ...actual, analisis } : actual));
          }}
        />
        <section
          aria-labelledby="titulo-perfil"
          className="entrada rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]"
        >
          <h2 id="titulo-perfil" className="text-lg font-semibold text-tinta">
            {t("Perfil del candidato")}
          </h2>
          <dl className="mt-4 flex flex-col gap-3">
            <Dato titulo={t("Correo")} valor={detalle.correo_candidato} />
            <Dato titulo={t("Teléfono")} valor={detalle.telefono} />
            <Dato titulo={t("Formación")} valor={detalle.formacion} />
            <Dato titulo={t("Experiencia")} valor={detalle.experiencia} />
            <Dato titulo={t("Certificaciones")} valor={detalle.certificaciones} />
            <Dato titulo={t("Habilidades")} valor={detalle.habilidades.join(", ")} />
          </dl>
        </section>
      </div>
    </div>
  );
}
