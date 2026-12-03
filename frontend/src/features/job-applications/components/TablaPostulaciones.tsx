"use client";

/** Tabla de postulaciones del reclutador, con cambio de estado sin salir de la lista. */

import Link from "next/link";
import { useState } from "react";

import { IconoFlecha } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Insignia } from "@/components/ui";
import { NivelCoincidencia } from "@/features/analysis/components/PanelAnalisis";
import {
  AVISO_DECISION,
  DialogoDecision,
  esDecision,
  type Decision,
} from "@/features/job-applications/components/DialogoDecision";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type EstadoPostulacion,
  type PostulacionReclutador,
} from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

const TEXTO_ANALISIS = {
  pendiente: "En proceso",
  en_procesamiento: "En proceso",
  error: "Con error",
  completado: "Completado",
} as const;

const ESTILO_ESTADO: Record<EstadoPostulacion, string> = {
  recibida: "bg-sky-50 text-sky-700 ring-sky-200",
  en_revision: "bg-amber-50 text-amber-800 ring-amber-200",
  seleccionada: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  no_seleccionada: "bg-slate-100 text-slate-700 ring-slate-200",
};

type Mensaje = { tipo: "exito" | "error"; texto: string };

function SelectorEstado({
  postulacion,
  onCambio,
  onMensaje,
}: {
  postulacion: PostulacionReclutador;
  onCambio: (p: PostulacionReclutador) => void;
  onMensaje: (mensaje: Mensaje | null) => void;
}) {
  const t = useTexto();
  const [guardando, setGuardando] = useState(false);
  const [decision, setDecision] = useState<Decision | null>(null);

  async function guardar(estado: EstadoPostulacion) {
    onMensaje(null);
    // La decisión envía un correo: antes se confirma y se piden los datos.
    if (esDecision(estado)) {
      setDecision(estado);
      return;
    }
    setGuardando(true);
    try {
      await api(`/reclutador/postulaciones/${postulacion.id}/estado`, {
        metodo: "PUT",
        cuerpo: { estado },
      });
      onCambio({ ...postulacion, estado });
    } catch (e) {
      onMensaje({ tipo: "error", texto: mensajeDeError(e) });
    } finally {
      setGuardando(false);
    }
  }

  return (
    <>
      <select
        aria-label={t("Cambiar el estado de {nombre}", { nombre: postulacion.nombre_candidato })}
        value={postulacion.estado}
        disabled={guardando}
        onChange={(e) => guardar(e.target.value as EstadoPostulacion)}
        className={`min-h-11 w-40 cursor-pointer rounded-full px-3 text-base font-medium ring-1 transition-all duration-200 ring-inset hover:shadow-sm disabled:animate-pulse md:min-h-8 md:text-xs ${ESTILO_ESTADO[postulacion.estado]}`}
      >
        {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
          <option key={valor} value={valor} className="bg-superficie text-tinta">
            {t(texto)}
          </option>
        ))}
      </select>
      {decision && (
        <DialogoDecision
          postulacionId={postulacion.id}
          nombre={postulacion.nombre_candidato}
          decision={decision}
          onCerrar={() => setDecision(null)}
          onGuardado={() => {
            setDecision(null);
            onMensaje({ tipo: "exito", texto: AVISO_DECISION });
            onCambio({ ...postulacion, estado: decision });
          }}
        />
      )}
    </>
  );
}

function Columna({ children }: { children: string }) {
  const t = useTexto();
  return (
    <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
      {t(children)}
    </th>
  );
}

export function TablaPostulaciones({
  postulaciones,
  conVacante = false,
  onCambio,
}: {
  postulaciones: PostulacionReclutador[];
  conVacante?: boolean;
  onCambio: (p: PostulacionReclutador) => void;
}) {
  const t = useTexto();
  const idioma = useIdioma();
  const [mensaje, setMensaje] = useState<Mensaje | null>(null);

  return (
    <>
      {mensaje && (
        <div className="mb-4">
          <Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso>
        </div>
      )}
      <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-superficie shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
        <table role="table" className="tabla-tarjetas w-full text-left text-sm">
          <caption className="sr-only">
            {conVacante
              ? t("Postulaciones de todas sus vacantes")
              : t("Postulaciones de la vacante")}
          </caption>
          <thead
            role="rowgroup"
            className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase"
          >
            <tr role="row">
              <Columna>Candidato</Columna>
              {conVacante && <Columna>Vacante</Columna>}
              <Columna>Fecha</Columna>
              <Columna>Estado</Columna>
              <Columna>Análisis</Columna>
              <Columna>Perfil</Columna>
              <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                <span className="sr-only">{t("Acciones")}</span>
              </th>
            </tr>
          </thead>
          <tbody role="rowgroup" className="divide-y divide-slate-100">
            {postulaciones.map((p) => (
              <tr role="row" key={p.id} className="transition-colors hover:bg-slate-50">
                <td role="cell" data-titulo={t("Candidato")} className="md:px-4 md:py-3">
                  <Link
                    href={`/reclutador/postulaciones/${p.id}`}
                    className="font-medium text-tinta hover:text-enlace"
                  >
                    {p.nombre_candidato}
                  </Link>
                </td>
                {conVacante && (
                  <td role="cell" data-titulo={t("Vacante")} className="md:px-4 md:py-3">
                    <Link
                      href={`/reclutador/vacantes/${p.vacante_id}/postulaciones`}
                      className="text-slate-700 hover:text-enlace hover:underline"
                    >
                      {cargoEnIdioma(p, idioma)}
                    </Link>
                  </td>
                )}
                <td
                  role="cell"
                  data-titulo={t("Fecha")}
                  className="text-slate-600 md:px-4 md:py-3 md:whitespace-nowrap"
                >
                  {formatearFecha(p.fecha, idioma)}
                </td>
                <td role="cell" data-titulo={t("Estado")} className="md:px-4 md:py-3">
                  <SelectorEstado postulacion={p} onCambio={onCambio} onMensaje={setMensaje} />
                </td>
                <td role="cell" data-titulo={t("Análisis")} className="md:px-4 md:py-3">
                  {p.nivel_coincidencia ? (
                    <NivelCoincidencia nivel={p.nivel_coincidencia} />
                  ) : (
                    <span className="text-slate-500">
                      {t(
                        (p.estado_analisis && TEXTO_ANALISIS[p.estado_analisis]) || "Sin análisis",
                      )}
                    </span>
                  )}
                </td>
                <td role="cell" data-titulo={t("Perfil")} className="md:px-4 md:py-3">
                  {p.requiere_revision ? (
                    <Insignia tono="ambar">{t("Revisar perfil")}</Insignia>
                  ) : (
                    <span className="text-slate-500">—</span>
                  )}
                </td>
                <td role="cell" className="text-right md:px-4 md:py-3">
                  <Link
                    href={`/reclutador/postulaciones/${p.id}`}
                    aria-label={t("Ver revisión de {nombre}", { nombre: p.nombre_candidato })}
                    className="group inline-flex min-h-11 items-center justify-center gap-1 rounded-lg border border-slate-300 bg-superficie px-3 py-1.5 text-xs font-medium whitespace-nowrap text-slate-700 shadow-xs transition-all hover:border-marca-300 hover:bg-marca-50 hover:text-enlace active:scale-[0.98] max-md:w-full md:min-h-9"
                  >
                    <TextoFijo>Ver revisión</TextoFijo>
                    <IconoFlecha className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
