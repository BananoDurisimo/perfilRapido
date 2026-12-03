"use client";

/** Listado de las vacantes del reclutador con filtro por estado (T23: RF-06). */

import Link from "next/link";
import { useEffect, useState } from "react";

import { IconoFlecha, IconoMaletin, IconoMas } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import {
  Aviso,
  BarraFiltros,
  EstadoVacio,
  Esqueleto,
  Insignia,
  Seleccion,
  Tarjeta,
  Titulo,
} from "@/components/ui";
import { AccionesVacante } from "@/features/vacancies/components/AccionesVacante";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_VACANTE, type Vacante } from "@/lib/esquemas";
import { enIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

type Filtro = Vacante["estado"] | "todas";

export const TONO_ESTADO = { borrador: "gris", publicada: "verde", cerrada: "rojo" } as const;

export function VacantesReclutador() {
  const t = useTexto();
  const idioma = useIdioma();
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
        <Titulo descripcion={t("Cree, publique y cierre vacantes, y revise sus postulaciones.")}>
          {t("Mis vacantes")}
        </Titulo>
        <Link
          href="/reclutador/vacantes/nueva"
          className="mb-5 inline-flex min-h-11 w-full items-center justify-center gap-1.5 rounded-xl bg-marca-700 px-4 py-2 text-sm font-semibold text-white shadow-sm transition-all hover:bg-marca-800 hover:shadow-md sm:mb-0 sm:min-h-10 sm:w-auto"
        >
          <IconoMas className="h-4 w-4" />
          <TextoFijo>Nueva vacante</TextoFijo>
        </Link>
      </div>
      <BarraFiltros>
        <Seleccion
          id="filtro-estado"
          etiqueta={t("Estado")}
          value={filtro}
          onChange={(e) => {
            setVacantes(null);
            setFiltro(e.target.value as Filtro);
          }}
        >
          <option value="todas">{t("Todas")}</option>
          <option value="borrador">{t("Borrador")}</option>
          <option value="publicada">{t("Publicada")}</option>
          <option value="cerrada">{t("Cerrada")}</option>
        </Seleccion>
      </BarraFiltros>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && vacantes === null && <Esqueleto filas={3} />}
      {vacantes?.length === 0 && (
        <EstadoVacio icono={<IconoMaletin />}>{t("No hay vacantes en este estado.")}</EstadoVacio>
      )}
      <ul className="flex flex-col gap-3">
        {vacantes?.map((vacante, i) => (
          <li key={vacante.id}>
            <Tarjeta
              interactiva
              retraso={Math.min(i, 8) * 40}
              className="flex flex-wrap items-start justify-between gap-4"
            >
              <div className="flex min-w-0 flex-col items-start gap-1.5">
                <h2 className="text-base font-semibold text-tinta">
                  <Link href={`/reclutador/vacantes/${vacante.id}`} className="hover:text-enlace">
                    {enIdioma(vacante, idioma).cargo}
                  </Link>
                </h2>
                <Insignia tono={TONO_ESTADO[vacante.estado]}>
                  {t("Estado")}: {t(ETIQUETAS_ESTADO_VACANTE[vacante.estado])}
                </Insignia>
                <Link
                  href={`/reclutador/vacantes/${vacante.id}/postulaciones`}
                  className="group mt-1 inline-flex items-center gap-1 text-sm font-medium text-enlace"
                >
                  <TextoFijo>Ver postulaciones</TextoFijo>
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
