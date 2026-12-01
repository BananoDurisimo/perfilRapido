"use client";

/** Listado y búsqueda por palabra clave de las vacantes publicadas (T21: RF-07). */

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";

import { Aviso, Boton, Cargando, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Vacante } from "@/lib/esquemas";

export function BuscadorVacantes() {
  const [busqueda, setBusqueda] = useState("");
  const [vacantes, setVacantes] = useState<Vacante[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    const consulta = busqueda ? `?q=${encodeURIComponent(busqueda)}` : "";
    api<Vacante[]>(`/vacantes${consulta}`, { señal: control.signal })
      .then((datos) => {
        setVacantes(datos);
        setError(null);
      })
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [busqueda]);

  function buscar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const formulario = new FormData(evento.currentTarget);
    setVacantes(null);
    setBusqueda(String(formulario.get("q") ?? "").trim());
  }

  return (
    <>
      <Titulo>Vacantes publicadas</Titulo>
      <form role="search" onSubmit={buscar} className="mb-6 flex gap-2">
        <label htmlFor="q" className="sr-only">
          Buscar por palabra clave
        </label>
        <input
          id="q"
          name="q"
          type="search"
          maxLength={100}
          placeholder="Cargo, habilidad o palabra clave"
          className="flex-1 rounded-md border border-slate-300 px-3 py-2"
        />
        <Boton type="submit">Buscar</Boton>
      </form>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && vacantes === null && <Cargando />}
      {vacantes?.length === 0 && (
        <p className="text-slate-600">
          {busqueda
            ? `No hay vacantes publicadas que coincidan con “${busqueda}”.`
            : "Por ahora no hay vacantes publicadas."}
        </p>
      )}
      <ul className="grid gap-4 md:grid-cols-2">
        {vacantes?.map((vacante) => (
          <li key={vacante.id} className="rounded-lg border border-slate-200 bg-white p-4">
            <h2 className="text-lg font-semibold text-slate-900">
              <Link href={`/vacantes/${vacante.id}`} className="hover:text-indigo-700">
                {vacante.cargo}
              </Link>
            </h2>
            <p className="mt-1 line-clamp-3 text-sm text-slate-700">{vacante.descripcion}</p>
            {vacante.requisitos.length > 0 && (
              <ul aria-label="Habilidades requeridas" className="mt-3 flex flex-wrap gap-1.5">
                {vacante.requisitos.map((r) => (
                  <li key={r.habilidad} className="rounded bg-slate-100 px-2 py-0.5 text-xs">
                    {r.habilidad}
                  </li>
                ))}
              </ul>
            )}
            <Link
              href={`/vacantes/${vacante.id}`}
              className="mt-3 inline-block text-sm font-medium text-indigo-700 underline"
            >
              Ver detalle y postularme
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
