"use client";

/** Listado de las vacantes del reclutador con filtro por estado (T23: RF-06). */

import Link from "next/link";
import { useEffect, useState } from "react";

import { IconoFlecha, IconoMaletin, IconoMas } from "@/components/iconos";
import { Aviso, EstadoVacio, Esqueleto, Insignia, Tarjeta, Titulo } from "@/components/ui";
import { AccionesVacante } from "@/features/vacancies/components/AccionesVacante";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_VACANTE, type Vacante } from "@/lib/esquemas";

type Filtro = Vacante["estado"] | "todas";

export const TONO_ESTADO = { borrador: "gris", publicada: "verde", cerrada: "rojo" } as const;

export function VacantesReclutador() {
  const [filtro, setFiltro] = useState<Filtro>("todas");
  const [vacantes, setVacantes] = useState<Vacante[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    const consulta = filtro === "todas" ? "" : `?estado=${filtro}`;
    api<Vacante[]>(`/reclutador/vacantes${consulta}`, { señal: control.signal })
      .then(setVacantes)
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [filtro]);

  function reemplazar(actualizada: Vacante) {
    setVacantes((actuales) =>
      (actuales ?? [])
        .map((v) => (v.id === actualizada.id ? actualizada : v))
        .filter((v) => filtro === "todas" || v.estado === filtro),
    );
  }

  return (
    <>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <Titulo descripcion="Cree, publique y cierre vacantes, y revise sus postulaciones.">
          Mis vacantes
        </Titulo>
        <Link
          href="/reclutador/vacantes/nueva"
          className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow-sm transition-all hover:bg-indigo-700 hover:shadow-md"
        >
          <IconoMas className="h-4 w-4" />
          Nueva vacante
        </Link>
      </div>
      <div className="mb-5 flex items-center gap-2">
        <label htmlFor="filtro-estado" className="text-sm font-medium text-slate-700">
          Estado
        </label>
        <select
          id="filtro-estado"
          value={filtro}
          onChange={(e) => {
            setVacantes(null);
            setFiltro(e.target.value as Filtro);
          }}
          className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100 focus:outline-none"
        >
          <option value="todas">Todas</option>
          <option value="borrador">Borrador</option>
          <option value="publicada">Publicada</option>
          <option value="cerrada">Cerrada</option>
        </select>
      </div>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && vacantes === null && <Esqueleto filas={3} />}
      {vacantes?.length === 0 && (
        <EstadoVacio icono={<IconoMaletin />}>No hay vacantes en este estado.</EstadoVacio>
      )}
      <ul className="flex flex-col gap-3">
        {vacantes?.map((vacante, i) => (
          <li key={vacante.id}>
            <Tarjeta
              interactiva
              retraso={Math.min(i, 8) * 40}
              className="flex flex-wrap items-start justify-between gap-4"
            >
              <div className="flex flex-col items-start gap-1.5">
                <h2 className="text-base font-semibold text-slate-900">
                  <Link
                    href={`/reclutador/vacantes/${vacante.id}`}
                    className="hover:text-indigo-700"
                  >
                    {vacante.cargo}
                  </Link>
                </h2>
                <Insignia tono={TONO_ESTADO[vacante.estado]}>
                  Estado: {ETIQUETAS_ESTADO_VACANTE[vacante.estado]}
                </Insignia>
                <Link
                  href={`/reclutador/vacantes/${vacante.id}/postulaciones`}
                  className="group mt-1 inline-flex items-center gap-1 text-sm font-medium text-indigo-700"
                >
                  Ver postulaciones
                  <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
                </Link>
              </div>
              <AccionesVacante
                vacante={vacante}
                onCambio={reemplazar}
                onEliminada={() =>
                  setVacantes((actuales) => (actuales ?? []).filter((v) => v.id !== vacante.id))
                }
              />
            </Tarjeta>
          </li>
        ))}
      </ul>
    </>
  );
}
