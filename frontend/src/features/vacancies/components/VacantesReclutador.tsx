"use client";

/** Listado de las vacantes del reclutador con filtro por estado (T23: RF-06). */

import Link from "next/link";
import { useEffect, useState } from "react";

import { Aviso, Cargando, Titulo } from "@/components/ui";
import { AccionesVacante } from "@/features/vacancies/components/AccionesVacante";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_VACANTE, type Vacante } from "@/lib/esquemas";

type Filtro = Vacante["estado"] | "todas";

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
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <Titulo>Mis vacantes</Titulo>
        <Link
          href="/reclutador/vacantes/nueva"
          className="rounded-md bg-indigo-700 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-800"
        >
          Nueva vacante
        </Link>
      </div>
      <div className="mb-4 flex items-center gap-2">
        <label htmlFor="filtro-estado" className="text-sm font-medium">
          Estado
        </label>
        <select
          id="filtro-estado"
          value={filtro}
          onChange={(e) => {
            setVacantes(null);
            setFiltro(e.target.value as Filtro);
          }}
          className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
        >
          <option value="todas">Todas</option>
          <option value="borrador">Borrador</option>
          <option value="publicada">Publicada</option>
          <option value="cerrada">Cerrada</option>
        </select>
      </div>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && vacantes === null && <Cargando />}
      {vacantes?.length === 0 && <p className="text-slate-600">No hay vacantes en este estado.</p>}
      <ul className="flex flex-col gap-3">
        {vacantes?.map((vacante) => (
          <li
            key={vacante.id}
            className="flex flex-wrap items-start justify-between gap-3 rounded-lg border border-slate-200 bg-white p-4"
          >
            <div>
              <h2 className="font-semibold">
                <Link href={`/reclutador/vacantes/${vacante.id}`} className="hover:text-indigo-700">
                  {vacante.cargo}
                </Link>
              </h2>
              <p className="text-sm text-slate-600">
                Estado: {ETIQUETAS_ESTADO_VACANTE[vacante.estado]}
              </p>
              <Link
                href={`/reclutador/vacantes/${vacante.id}/postulaciones`}
                className="text-sm text-indigo-700 underline"
              >
                Ver postulaciones
              </Link>
            </div>
            <AccionesVacante
              vacante={vacante}
              onCambio={reemplazar}
              onEliminada={() =>
                setVacantes((actuales) => (actuales ?? []).filter((v) => v.id !== vacante.id))
              }
            />
          </li>
        ))}
      </ul>
    </>
  );
}
