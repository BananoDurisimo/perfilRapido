"use client";

/**
 * Postulaciones de una vacante con filtros por estado y nivel de coincidencia
 * (T24: RF-15). El orden es por fecha de postulación, no por nivel: el sistema no
 * prioriza ni descarta candidatos.
 */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { IconoFlecha, IconoUsuarios } from "@/components/iconos";
import {
  Aviso,
  BarraFiltros,
  Esqueleto,
  EstadoVacio,
  Insignia,
  Seleccion,
  Titulo,
  Volver,
} from "@/components/ui";
import { InsigniaPostulacion } from "@/components/insignias";
import { NivelCoincidencia } from "@/features/analysis/components/PanelAnalisis";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type EstadoPostulacion,
  type PostulacionReclutador,
  type Vacante,
} from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { useIdioma, useTexto } from "@/lib/useTexto";

const TEXTO_ANALISIS = {
  pendiente: "En proceso",
  en_procesamiento: "En proceso",
  error: "Con error",
  completado: "Completado",
} as const;

export function PostulacionesVacante() {
  const t = useTexto();
  const idioma = useIdioma();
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
      <Volver href={`/reclutador/vacantes/${vacanteId}`} className="mb-3">
        {t("Volver a la vacante")}
      </Volver>
      <Titulo>
        {t("Postulaciones")}
        {vacante ? `: ${vacante.cargo}` : ""}
      </Titulo>
      <BarraFiltros>
        <Seleccion
          id="filtro-estado"
          etiqueta={t("Estado")}
          value={estado}
          onChange={(e) => {
            setPostulaciones(null);
            setEstado(e.target.value as EstadoPostulacion | "");
          }}
        >
          <option value="">{t("Todos")}</option>
          {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
            <option key={valor} value={valor}>
              {t(texto)}
            </option>
          ))}
        </Seleccion>
        <Seleccion
          id="filtro-nivel"
          etiqueta={t("Nivel de coincidencia")}
          value={nivel}
          onChange={(e) => setNivel(e.target.value as typeof nivel)}
        >
          <option value="">{t("Todos")}</option>
          <option value="alto">{t("Alta")}</option>
          <option value="medio">{t("Media")}</option>
          <option value="bajo">{t("Baja")}</option>
        </Seleccion>
      </BarraFiltros>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && postulaciones === null && <Esqueleto filas={3} />}
      {postulaciones && visibles.length === 0 && (
        <EstadoVacio icono={<IconoUsuarios />}>
          {t("No hay postulaciones con estos filtros.")}
        </EstadoVacio>
      )}
      {visibles.length > 0 && (
        <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-superficie shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <table role="table" className="tabla-tarjetas w-full text-left text-sm">
            <caption className="sr-only">{t("Postulaciones de la vacante")}</caption>
            <thead
              role="rowgroup"
              className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase"
            >
              <tr role="row">
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  {t("Candidato")}
                </th>
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  {t("Fecha")}
                </th>
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  {t("Estado")}
                </th>
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  {t("Análisis")}
                </th>
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  {t("Perfil")}
                </th>
                <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                  <span className="sr-only">{t("Acciones")}</span>
                </th>
              </tr>
            </thead>
            <tbody role="rowgroup" className="divide-y divide-slate-100">
              {visibles.map((p) => (
                <tr role="row" key={p.id} className="transition-colors hover:bg-slate-50">
                  <td role="cell" data-titulo="Candidato" className="md:px-4 md:py-3">
                    <Link
                      href={`/reclutador/postulaciones/${p.id}`}
                      className="font-medium text-tinta hover:text-enlace"
                    >
                      {p.nombre_candidato}
                    </Link>
                  </td>
                  <td role="cell" data-titulo="Fecha" className="md:px-4 md:py-3 text-slate-600">
                    {formatearFecha(p.fecha, idioma)}
                  </td>
                  <td role="cell" data-titulo="Estado" className="md:px-4 md:py-3">
                    <InsigniaPostulacion estado={p.estado} />
                  </td>
                  <td role="cell" data-titulo="Análisis" className="md:px-4 md:py-3">
                    {p.nivel_coincidencia ? (
                      <NivelCoincidencia nivel={p.nivel_coincidencia} />
                    ) : (
                      <span className="text-slate-500">
                        {t(
                          (p.estado_analisis && TEXTO_ANALISIS[p.estado_analisis]) ||
                            "Sin análisis",
                        )}
                      </span>
                    )}
                  </td>
                  <td role="cell" data-titulo="Perfil" className="md:px-4 md:py-3">
                    {p.requiere_revision ? (
                      <Insignia tono="ambar">{t("Revisar perfil")}</Insignia>
                    ) : (
                      <span className="text-slate-500">—</span>
                    )}
                  </td>
                  <td role="cell" className="md:px-4 md:py-3 text-right">
                    <Link
                      href={`/reclutador/postulaciones/${p.id}`}
                      aria-label={t("Ver revisión de {nombre}", { nombre: p.nombre_candidato })}
                      className="group inline-flex min-h-11 items-center justify-center gap-1 rounded-lg border border-slate-300 bg-superficie px-3 py-1.5 text-xs max-md:w-full md:min-h-9 font-medium whitespace-nowrap text-slate-700 shadow-xs transition-colors hover:border-marca-300 hover:bg-marca-50 hover:text-enlace"
                    >
                      {t("Ver revisión")}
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
