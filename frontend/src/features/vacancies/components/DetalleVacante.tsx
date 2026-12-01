"use client";

/** Detalle de una vacante publicada con el botón de postulación (T21: RF-07 y RF-11). */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { IconoFlechaIzquierda } from "@/components/iconos";
import { Aviso, Esqueleto } from "@/components/ui";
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
    <div className="flex flex-col gap-5">
      <Link
        href="/vacantes"
        className="group inline-flex items-center gap-1.5 self-start text-sm font-medium text-slate-600 transition-colors hover:text-indigo-700"
      >
        <IconoFlechaIzquierda className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
        Volver a las vacantes
      </Link>
      {!idValido && <Aviso tipo="error">La vacante no existe.</Aviso>}
      {error && <Aviso tipo="error">{error}</Aviso>}
      {idValido && !error && !vacante && <Esqueleto filas={1} />}
      {vacante && (
        <article className="entrada overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
          <header className="border-b border-slate-100 bg-gradient-to-r from-indigo-50/70 to-white px-6 py-5">
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900">
              {vacante.cargo}
            </h1>
          </header>
          <div className="flex flex-col gap-6 p-6">
            <p className="leading-relaxed whitespace-pre-line text-slate-700">
              {vacante.descripcion}
            </p>
            <dl className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-50 px-4 py-3">
                <dt className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                  Formación requerida
                </dt>
                <dd className="mt-1 text-slate-900">
                  {vacante.formacion_requerida ?? "No especificada"}
                </dd>
              </div>
              <div className="rounded-lg bg-slate-50 px-4 py-3">
                <dt className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                  Experiencia requerida
                </dt>
                <dd className="mt-1 text-slate-900">
                  {vacante.experiencia_requerida ?? "No especificada"}
                </dd>
              </div>
            </dl>
            {vacante.requisitos.length > 0 && (
              <section>
                <h2 className="text-xs font-medium tracking-wide text-slate-500 uppercase">
                  Habilidades requeridas
                </h2>
                <ul className="mt-2 flex flex-wrap gap-2">
                  {vacante.requisitos.map((r) => (
                    <li
                      key={r.habilidad}
                      className="rounded-md bg-indigo-50 px-2.5 py-1 text-sm font-medium text-indigo-800"
                    >
                      {r.habilidad}
                      {r.nivel ? (
                        <span className="font-normal text-indigo-600"> ({r.nivel})</span>
                      ) : (
                        ""
                      )}
                    </li>
                  ))}
                </ul>
              </section>
            )}
            <div className="border-t border-slate-100 pt-5">
              <BotonPostulacion vacanteId={vacante.id} />
            </div>
          </div>
        </article>
      )}
    </div>
  );
}
