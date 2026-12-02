"use client";

/**
 * Postulaciones de una vacante con filtros por estado y nivel de coincidencia
 * (T24: RF-15). El orden es por fecha de postulación, no por nivel: el sistema no
 * prioriza ni descarta candidatos.
 */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { IconoFlecha, IconoFlechaIzquierda, IconoUsuarios } from "@/components/iconos";
import { Aviso, Esqueleto, EstadoVacio, Insignia, Titulo } from "@/components/ui";
import { InsigniaPostulacion } from "@/components/insignias";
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
        className="group mb-4 inline-flex items-center gap-1.5 self-start text-sm font-medium text-slate-600 transition-colors hover:text-marca-700"
      >
        <IconoFlechaIzquierda className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
        Volver a la vacante
      </Link>
      <Titulo>Postulaciones{vacante ? `: ${vacante.cargo}` : ""}</Titulo>
      <div className="mb-5 flex flex-wrap gap-4">
        <div className="flex items-center gap-2">
          <label htmlFor="filtro-estado" className="text-sm font-medium text-slate-700">
            Estado
          </label>
          <select
            id="filtro-estado"
            value={estado}
            onChange={(e) => {
              setPostulaciones(null);
              setEstado(e.target.value as EstadoPostulacion | "");
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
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
          <label htmlFor="filtro-nivel" className="text-sm font-medium text-slate-700">
            Nivel de coincidencia
          </label>
          <select
            id="filtro-nivel"
            value={nivel}
            onChange={(e) => setNivel(e.target.value as typeof nivel)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
          >
            <option value="">Todos</option>
            <option value="alto">Alta</option>
            <option value="medio">Media</option>
            <option value="bajo">Baja</option>
          </select>
        </div>
      </div>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && postulaciones === null && <Esqueleto filas={3} />}
      {postulaciones && visibles.length === 0 && (
        <EstadoVacio icono={<IconoUsuarios />}>No hay postulaciones con estos filtros.</EstadoVacio>
      )}
      {visibles.length > 0 && (
        <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-white shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Postulaciones de la vacante</caption>
            <thead className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase">
              <tr>
                <th scope="col" className="px-4 py-3 font-medium">
                  Candidato
                </th>
                <th scope="col" className="px-4 py-3 font-medium">
                  Fecha
                </th>
                <th scope="col" className="px-4 py-3 font-medium">
                  Estado
                </th>
                <th scope="col" className="px-4 py-3 font-medium">
                  Análisis
                </th>
                <th scope="col" className="px-4 py-3 font-medium">
                  Perfil
                </th>
                <th scope="col" className="px-4 py-3 font-medium">
                  <span className="sr-only">Acciones</span>
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {visibles.map((p) => (
                <tr key={p.id} className="transition-colors hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <Link
                      href={`/reclutador/postulaciones/${p.id}`}
                      className="font-medium text-tinta hover:text-marca-700"
                    >
                      {p.nombre_candidato}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {formatoFecha.format(new Date(p.fecha))}
                  </td>
                  <td className="px-4 py-3">
                    <InsigniaPostulacion estado={p.estado} />
                  </td>
                  <td className="px-4 py-3">
                    {p.nivel_coincidencia ? (
                      <NivelCoincidencia nivel={p.nivel_coincidencia} />
                    ) : (
                      <span className="text-slate-500">
                        {(p.estado_analisis && TEXTO_ANALISIS[p.estado_analisis]) || "Sin análisis"}
                      </span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    {p.requiere_revision ? (
                      <Insignia tono="ambar">Revisar perfil</Insignia>
                    ) : (
                      <span className="text-slate-400">—</span>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link
                      href={`/reclutador/postulaciones/${p.id}`}
                      aria-label={`Ver revisión de ${p.nombre_candidato}`}
                      className="group inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium whitespace-nowrap text-slate-700 shadow-xs transition-colors hover:border-marca-300 hover:bg-marca-50 hover:text-marca-700"
                    >
                      Ver revisión
                      <IconoFlecha className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
