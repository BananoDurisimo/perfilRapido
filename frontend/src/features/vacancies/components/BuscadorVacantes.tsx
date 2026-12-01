"use client";

/** Listado y búsqueda por palabra clave de las vacantes publicadas (T21: RF-07). */

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";

import { IconoBuscar, IconoFlecha, IconoMaletin } from "@/components/iconos";
import { Habilidades } from "@/components/insignias";
import { Aviso, Boton, EstadoVacio, Esqueleto, Tarjeta, Titulo } from "@/components/ui";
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
      <Titulo descripcion="Explore las oportunidades disponibles y postúlese con su hoja de vida.">
        Vacantes publicadas
      </Titulo>
      <form role="search" onSubmit={buscar} className="mb-8 flex gap-2">
        <label htmlFor="q" className="sr-only">
          Buscar por palabra clave
        </label>
        <div className="relative flex-1">
          <IconoBuscar className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            id="q"
            name="q"
            type="search"
            maxLength={100}
            placeholder="Cargo, habilidad o palabra clave"
            className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pr-3 pl-9 shadow-xs transition-colors hover:border-slate-400 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100 focus:outline-none"
          />
        </div>
        <Boton type="submit">Buscar</Boton>
      </form>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && vacantes === null && <Esqueleto filas={4} />}
      {vacantes?.length === 0 && (
        <EstadoVacio icono={<IconoMaletin />}>
          {busqueda
            ? `No hay vacantes publicadas que coincidan con “${busqueda}”.`
            : "Por ahora no hay vacantes publicadas."}
        </EstadoVacio>
      )}
      <ul className="grid gap-4 md:grid-cols-2">
        {vacantes?.map((vacante, i) => (
          <li key={vacante.id}>
            <Tarjeta interactiva retraso={Math.min(i, 8) * 50} className="flex h-full flex-col">
              <h2 className="text-lg font-semibold text-slate-900">
                <Link href={`/vacantes/${vacante.id}`} className="hover:text-indigo-700">
                  {vacante.cargo}
                </Link>
              </h2>
              <p className="mt-1.5 line-clamp-3 flex-1 text-sm leading-relaxed text-slate-600">
                {vacante.descripcion}
              </p>
              <div className="mt-4">
                <Habilidades
                  etiqueta="Habilidades requeridas"
                  nombres={vacante.requisitos.map((r) => r.habilidad)}
                />
              </div>
              <Link
                href={`/vacantes/${vacante.id}`}
                className="group mt-4 inline-flex items-center gap-1 self-start text-sm font-medium text-indigo-700"
              >
                Ver detalle y postularme
                <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
              </Link>
            </Tarjeta>
          </li>
        ))}
      </ul>
    </>
  );
}
