"use client";

/**
 * Postulaciones de una vacante con filtros por estado y nivel de coincidencia
 * (T24: RF-15). El orden es por fecha de postulación, no por nivel: el sistema no
 * prioriza ni descarta candidatos.
 */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { Aviso, Cargando, Titulo } from "@/components/ui";
import { NivelCoincidencia } from "@/features/analysis/components/PanelAnalisis";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type EstadoPostulacion,
  type PostulacionReclutador,
  type Vacante,
} from "@/lib/esquemas";

const formatoFecha = new Intl.DateTimeFormat("es-CO", { dateStyle: "medium" });
const TEXTO_ANALISIS = {
  pendiente: "En proceso",
  en_procesamiento: "En proceso",
  error: "Con error",
  completado: "Completado",
} as const;

export function PostulacionesVacante() {
  const vacanteId = Number(useParams<{ id: string }>().id);
  const [vacante, setVacante] = useState<Vacante | null>(null);
  const [estado, setEstado] = useState<EstadoPostulacion | "">("");
  const [nivel, setNivel] = useState<"alto" | "medio" | "bajo" | "">("");
  const [postulaciones, setPostulaciones] = useState<PostulacionReclutador[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Vacante>(`/reclutador/vacantes/${vacanteId}`)
      .then(setVacante)
      .catch((e) => setError(mensajeDeError(e)));
  }, [vacanteId]);

  useEffect(() => {
    const control = new AbortController();
    const consulta = estado ? `?estado=${estado}` : "";
    api<PostulacionReclutador[]>(`/reclutador/vacantes/${vacanteId}/postulaciones${consulta}`, {
      señal: control.signal,
    })
      .then(setPostulaciones)
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [vacanteId, estado]);

  const visibles = useMemo(
    () => (postulaciones ?? []).filter((p) => !nivel || p.nivel_coincidencia === nivel),
    [postulaciones, nivel],
  );

  return (
    <>
      <Link
        href={`/reclutador/vacantes/${vacanteId}`}
        className="text-sm text-indigo-700 underline"
      >
        ← Volver a la vacante
      </Link>
      <Titulo>Postulaciones{vacante ? `: ${vacante.cargo}` : ""}</Titulo>
      <div className="mb-4 flex flex-wrap gap-4">
        <div className="flex items-center gap-2">
          <label htmlFor="filtro-estado" className="text-sm font-medium">
            Estado
          </label>
          <select
            id="filtro-estado"
            value={estado}
            onChange={(e) => {
              setPostulaciones(null);
              setEstado(e.target.value as EstadoPostulacion | "");
            }}
            className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
          >
            <option value="">Todos</option>
            {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {texto}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <label htmlFor="filtro-nivel" className="text-sm font-medium">
            Nivel de coincidencia
          </label>
          <select
            id="filtro-nivel"
            value={nivel}
            onChange={(e) => setNivel(e.target.value as typeof nivel)}
            className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
          >
            <option value="">Todos</option>
            <option value="alto">Alta</option>
            <option value="medio">Media</option>
            <option value="bajo">Baja</option>
          </select>
        </div>
      </div>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && postulaciones === null && <Cargando />}
      {postulaciones && visibles.length === 0 && (
        <p className="text-slate-600">No hay postulaciones con estos filtros.</p>
      )}
      {visibles.length > 0 && (
        <table className="w-full border-collapse overflow-hidden rounded-lg bg-white text-left text-sm">
          <caption className="sr-only">Postulaciones de la vacante</caption>
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th scope="col" className="px-4 py-2">
                Candidato
              </th>
              <th scope="col" className="px-4 py-2">
                Fecha
              </th>
              <th scope="col" className="px-4 py-2">
                Estado
              </th>
              <th scope="col" className="px-4 py-2">
                Análisis
              </th>
              <th scope="col" className="px-4 py-2">
                Revisión
              </th>
            </tr>
          </thead>
          <tbody>
            {visibles.map((p) => (
              <tr key={p.id} className="border-t border-slate-200">
                <td className="px-4 py-2">
                  <Link
                    href={`/reclutador/postulaciones/${p.id}`}
                    className="text-indigo-700 underline"
                  >
                    {p.nombre_candidato}
                  </Link>
                </td>
                <td className="px-4 py-2">{formatoFecha.format(new Date(p.fecha))}</td>
                <td className="px-4 py-2">{ETIQUETAS_ESTADO_POSTULACION[p.estado]}</td>
                <td className="px-4 py-2">
                  {p.nivel_coincidencia ? (
                    <NivelCoincidencia nivel={p.nivel_coincidencia} />
                  ) : (
                    (p.estado_analisis && TEXTO_ANALISIS[p.estado_analisis]) || "Sin análisis"
                  )}
                </td>
                <td className="px-4 py-2">{p.requiere_revision ? "Revisar perfil" : "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
