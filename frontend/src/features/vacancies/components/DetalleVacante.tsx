"use client";

/** Detalle de una vacante publicada con el botón de postulación (T21: RF-07 y RF-11). */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Aviso, Cargando } from "@/components/ui";
import { BotonPostulacion } from "@/features/job-applications/components/BotonPostulacion";
import { api, mensajeDeError } from "@/lib/api";
import type { Vacante } from "@/lib/esquemas";

export function DetalleVacante() {
  const id = Number(useParams<{ id: string }>().id);
  const [vacante, setVacante] = useState<Vacante | null>(null);
  const [error, setError] = useState<string | null>(null);

  const idValido = Number.isInteger(id) && id > 0;

  useEffect(() => {
    if (!idValido) return;
    api<Vacante>(`/vacantes/${id}`)
      .then(setVacante)
      .catch((e) => setError(mensajeDeError(e)));
  }, [id, idValido]);

  return (
    <div className="flex flex-col gap-4">
      <Link href="/vacantes" className="text-sm text-indigo-700 underline">
        ← Volver a las vacantes
      </Link>
      {!idValido && <Aviso tipo="error">La vacante no existe.</Aviso>}
      {error && <Aviso tipo="error">{error}</Aviso>}
      {idValido && !error && !vacante && <Cargando />}
      {vacante && (
        <article className="flex flex-col gap-4 rounded-lg border border-slate-200 bg-white p-6">
          <h1 className="text-2xl font-semibold text-slate-900">{vacante.cargo}</h1>
          <p className="whitespace-pre-line text-slate-800">{vacante.descripcion}</p>
          <dl className="grid gap-3 sm:grid-cols-2">
            <div>
              <dt className="text-sm font-medium text-slate-500">Formación requerida</dt>
              <dd>{vacante.formacion_requerida ?? "No especificada"}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-slate-500">Experiencia requerida</dt>
              <dd>{vacante.experiencia_requerida ?? "No especificada"}</dd>
            </div>
          </dl>
          {vacante.requisitos.length > 0 && (
            <section>
              <h2 className="text-sm font-medium text-slate-500">Habilidades requeridas</h2>
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {vacante.requisitos.map((r) => (
                  <li key={r.habilidad} className="rounded bg-slate-100 px-2 py-0.5 text-sm">
                    {r.habilidad}
                    {r.nivel ? ` (${r.nivel})` : ""}
                  </li>
                ))}
              </ul>
            </section>
          )}
          <BotonPostulacion vacanteId={vacante.id} />
        </article>
      )}
    </div>
  );
}
