"use client";

/**
 * Postulaciones de una vacante con búsqueda y filtros por estado y análisis (T24: RF-15).
 * El orden es por fecha o por nombre, no por nivel: el sistema no prioriza ni descarta
 * candidatos.
 */

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { IconoUsuarios } from "@/components/iconos";
import {
  Aviso,
  BarraFiltros,
  Esqueleto,
  EstadoVacio,
  Seleccion,
  Titulo,
  Volver,
} from "@/components/ui";
import {
  BusquedaPostulaciones,
  CantidadPostulaciones,
  FiltroAnalisis,
  OrdenPostulaciones,
  useFiltrosPostulaciones,
} from "@/features/job-applications/components/FiltrosPostulaciones";
import { TablaPostulaciones } from "@/features/job-applications/components/TablaPostulaciones";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type EstadoPostulacion,
  type PostulacionReclutador,
  type Vacante,
} from "@/lib/esquemas";
import { enIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export function PostulacionesVacante() {
  const t = useTexto();
  const idioma = useIdioma();
  const vacanteId = Number(useParams<{ id: string }>().id);
  const [vacante, setVacante] = useState<Vacante | null>(null);
  const [estado, setEstado] = useState<EstadoPostulacion | "">("");
  const [postulaciones, setPostulaciones] = useState<PostulacionReclutador[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const filtros = useFiltrosPostulaciones(postulaciones);

  useEffect(() => {
    api<Vacante>(`/reclutador/vacantes/${vacanteId}`)
      .then(setVacante)
      .catch((e) => setError(mensajeDeError(e)));
  }, [vacanteId]);

  useEffect(() => {
    const control = new AbortController();
    const consulta = estado ? `?estado=${estado}` : "";
    api<PostulacionReclutador[]>(`/reclutador/vacantes/${vacanteId}/postulaciones${consulta}`, {
      señal: control.signal,
    })
      .then(setPostulaciones)
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [vacanteId, estado]);

  function reemplazar(nueva: PostulacionReclutador) {
    setPostulaciones((actuales) =>
      (actuales ?? [])
        .map((p) => (p.id === nueva.id ? nueva : p))
        .filter((p) => !estado || p.estado === estado),
    );
  }

  return (
    <>
      <Volver href={`/reclutador/vacantes/${vacanteId}`} className="mb-3">
        {t("Volver a la vacante")}
      </Volver>
      <Titulo>
        {t("Postulaciones")}
        {vacante ? `: ${enIdioma(vacante, idioma).cargo}` : ""}
      </Titulo>
      <BarraFiltros>
        <BusquedaPostulaciones filtros={filtros} />
        <Seleccion
          id="filtro-estado"
          etiqueta={t("Estado")}
          value={estado}
          onChange={(e) => {
            setPostulaciones(null);
            setEstado(e.target.value as EstadoPostulacion | "");
          }}
        >
          <option value="">{t("Todos")}</option>
          {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
            <option key={valor} value={valor}>
              {t(texto)}
            </option>
          ))}
        </Seleccion>
        <FiltroAnalisis filtros={filtros} />
        <OrdenPostulaciones filtros={filtros} />
      </BarraFiltros>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && postulaciones === null && <Esqueleto filas={3} />}
      {postulaciones && filtros.visibles.length === 0 && (
        <EstadoVacio icono={<IconoUsuarios />}>
          {t("No hay postulaciones con estos filtros.")}
        </EstadoVacio>
      )}
      {filtros.visibles.length > 0 && (
        <>
          <CantidadPostulaciones cantidad={filtros.visibles.length} />
          <TablaPostulaciones postulaciones={filtros.visibles} onCambio={reemplazar} />
        </>
      )}
    </>
  );
}
