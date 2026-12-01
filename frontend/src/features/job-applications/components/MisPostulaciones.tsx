"use client";

/**
 * Mis postulaciones (T22: RF-12): vacante, fecha y estado. El candidato nunca ve el
 * análisis ni el nivel de coincidencia.
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { Aviso, Cargando, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_POSTULACION, type PostulacionCandidato } from "@/lib/esquemas";

const formatoFecha = new Intl.DateTimeFormat("es-CO", { dateStyle: "medium" });

export function MisPostulaciones() {
  const [postulaciones, setPostulaciones] = useState<PostulacionCandidato[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<PostulacionCandidato[]>("/candidato/postulaciones")
      .then(setPostulaciones)
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  return (
    <>
      <Titulo>Mis postulaciones</Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !postulaciones && <Cargando />}
      {postulaciones?.length === 0 && (
        <p className="text-slate-600">
          Aún no se ha postulado.{" "}
          <Link href="/vacantes" className="text-indigo-700 underline">
            Ver vacantes publicadas
          </Link>
        </p>
      )}
      {postulaciones && postulaciones.length > 0 && (
        <table className="w-full border-collapse overflow-hidden rounded-lg bg-white text-left text-sm">
          <caption className="sr-only">Mis postulaciones</caption>
          <thead className="bg-slate-100 text-slate-700">
            <tr>
              <th scope="col" className="px-4 py-2">
                Vacante
              </th>
              <th scope="col" className="px-4 py-2">
                Fecha
              </th>
              <th scope="col" className="px-4 py-2">
                Estado
              </th>
            </tr>
          </thead>
          <tbody>
            {postulaciones.map((p) => (
              <tr key={p.id} className="border-t border-slate-200">
                <td className="px-4 py-2">
                  <Link href={`/vacantes/${p.vacante_id}`} className="text-indigo-700 underline">
                    {p.cargo}
                  </Link>
                </td>
                <td className="px-4 py-2">{formatoFecha.format(new Date(p.fecha))}</td>
                <td className="px-4 py-2">{ETIQUETAS_ESTADO_POSTULACION[p.estado]}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
