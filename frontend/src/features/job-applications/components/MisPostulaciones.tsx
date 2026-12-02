"use client";

/**
 * Mis postulaciones (T22: RF-12): vacante, fecha y estado. El candidato nunca ve el
 * análisis ni el nivel de coincidencia.
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { IconoLista } from "@/components/iconos";
import { InsigniaPostulacion } from "@/components/insignias";
import { Aviso, EstadoVacio, Esqueleto, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { PostulacionCandidato } from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { useIdioma, useTexto } from "@/lib/useTexto";

export function MisPostulaciones() {
  const t = useTexto();
  const idioma = useIdioma();
  const [postulaciones, setPostulaciones] = useState<PostulacionCandidato[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<PostulacionCandidato[]>("/candidato/postulaciones")
      .then(setPostulaciones)
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  return (
    <>
      <Titulo descripcion={t("Siga el estado de cada vacante a la que se ha postulado.")}>
        {t("Mis postulaciones")}
      </Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !postulaciones && <Esqueleto filas={2} />}
      {postulaciones?.length === 0 && (
        <EstadoVacio icono={<IconoLista />}>
          {t("Aún no se ha postulado.")}{" "}
          <Link href="/vacantes" className="font-medium text-enlace hover:underline">
            {t("Ver vacantes publicadas")}
          </Link>
        </EstadoVacio>
      )}
      {postulaciones && postulaciones.length > 0 && (
        <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-superficie shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <table role="table" className="tabla-tarjetas w-full text-left text-sm">
            <caption className="sr-only">{t("Mis postulaciones")}</caption>
            <thead
              role="rowgroup"
              className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase"
            >
              <tr role="row">
                <th role="columnheader" scope="col" className="px-5 py-3 font-medium">
                  {t("Vacante")}
                </th>
                <th role="columnheader" scope="col" className="px-5 py-3 font-medium">
                  {t("Fecha")}
                </th>
                <th role="columnheader" scope="col" className="px-5 py-3 font-medium">
                  {t("Estado")}
                </th>
              </tr>
            </thead>
            <tbody role="rowgroup" className="divide-y divide-slate-100">
              {postulaciones.map((p) => (
                <tr role="row" key={p.id} className="transition-colors hover:bg-slate-50">
                  <td role="cell" data-titulo="Vacante" className="md:px-5 md:py-3.5">
                    <Link
                      href={`/vacantes/${p.vacante_id}`}
                      className="font-medium text-tinta hover:text-enlace"
                    >
                      {p.cargo}
                    </Link>
                  </td>
                  <td role="cell" data-titulo="Fecha" className="md:px-5 md:py-3.5 text-slate-600">
                    {formatearFecha(p.fecha, idioma)}
                  </td>
                  <td role="cell" data-titulo="Estado" className="md:px-5 md:py-3.5">
                    <InsigniaPostulacion estado={p.estado} />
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
