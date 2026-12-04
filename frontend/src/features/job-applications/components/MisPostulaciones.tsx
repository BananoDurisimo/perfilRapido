"use client";

/**
 * Mis postulaciones (T22: RF-12): vacante, fecha y estado. El candidato nunca ve el
 * análisis ni el nivel de coincidencia. Las que cambiaron de estado desde la última visita
 * se resaltan y, al mostrarse, dejan de contar como novedad. Las seleccionadas tienen el
 * botón «Detalle o citación» con la misma información del correo.
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { IconoLista } from "@/components/iconos";
import { InsigniaPostulacion } from "@/components/insignias";
import { Aviso, Boton, EstadoVacio, Esqueleto, Titulo } from "@/components/ui";
import { DialogoCitacion } from "@/features/job-applications/components/DialogoCitacion";
import { marcarNovedadesVistas, useNovedades } from "@/features/job-applications/novedades";
import { api, mensajeDeError } from "@/lib/api";
import type { PostulacionCandidato } from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";
import { useIdioma, useTexto } from "@/lib/useTexto";

const NINGUNA: ReadonlySet<number> = new Set();

export function MisPostulaciones() {
  const t = useTexto();
  const idioma = useIdioma();
  const [postulaciones, setPostulaciones] = useState<PostulacionCandidato[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [citacionAbierta, setCitacionAbierta] = useState<PostulacionCandidato | null>(null);

  // El resaltado dura mientras se ve la página: al salir de ella se reinicia.
  const [resaltadas, setResaltadas] = useEstadoDeEnvio(NINGUNA);
  const hayNovedades = useNovedades() > 0;

  // Si llega una novedad con la página abierta, la lista se actualiza sola.
  useEffect(() => {
    const control = new AbortController();
    api<PostulacionCandidato[]>("/candidato/postulaciones", { señal: control.signal })
      .then((datos) => {
        setPostulaciones(datos);
        setError(null);
        const ids = datos.filter((p) => p.novedad).map((p) => p.id);
        if (ids.length > 0) {
          setResaltadas((actuales) => new Set([...actuales, ...ids]));
          marcarNovedadesVistas(ids);
        }
      })
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [hayNovedades, setResaltadas]);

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
                <tr
                  role="row"
                  key={p.id}
                  className={`transition-colors ${resaltadas.has(p.id) ? "bg-marca-50/60 hover:bg-marca-50" : "hover:bg-slate-50"}`}
                >
                  <td role="cell" data-titulo={t("Vacante")} className="md:px-5 md:py-3.5">
                    <Link
                      href={`/vacantes/${p.vacante_id}`}
                      className="font-medium text-tinta hover:text-enlace"
                    >
                      {cargoEnIdioma(p, idioma)}
                    </Link>
                  </td>
                  <td
                    role="cell"
                    data-titulo={t("Fecha")}
                    className="md:px-5 md:py-3.5 text-slate-600"
                  >
                    {formatearFecha(p.fecha, idioma)}
                  </td>
                  <td role="cell" data-titulo={t("Estado")} className="md:px-5 md:py-3.5">
                    <span className="inline-flex flex-wrap items-center justify-end gap-2">
                      <InsigniaPostulacion estado={p.estado} />
                      {p.estado === "seleccionada" && (
                        <Boton
                          type="button"
                          variante="secundario"
                          onClick={() => setCitacionAbierta(p)}
                          aria-label={t("Detalle o citación de {cargo}", {
                            cargo: cargoEnIdioma(p, idioma),
                          })}
                          className="max-md:w-full"
                        >
                          {t("Detalle o citación")}
                        </Boton>
                      )}
                      {resaltadas.has(p.id) && (
                        <span className="inline-flex animate-aparecer items-center gap-1.5 text-xs font-semibold text-red-700">
                          <span aria-hidden="true" className="h-2 w-2 rounded-full bg-red-500" />
                          {t("Cambio reciente")}
                        </span>
                      )}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {citacionAbierta && (
        <DialogoCitacion
          cargo={cargoEnIdioma(citacionAbierta, idioma)}
          citacion={citacionAbierta.citacion}
          onCerrar={() => setCitacionAbierta(null)}
        />
      )}
    </>
  );
}
