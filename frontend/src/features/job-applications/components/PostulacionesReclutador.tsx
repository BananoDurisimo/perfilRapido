"use client";

/**
 * Todas las postulaciones a las vacantes del reclutador (RF-15). El orden es por fecha o
 * por nombre, no por nivel: el sistema no prioriza ni descarta candidatos.
 */

import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { IconoUsuarios } from "@/components/iconos";
import { Aviso, BarraFiltros, Esqueleto, EstadoVacio, Seleccion, Titulo } from "@/components/ui";
import { esCategoria } from "@/features/job-applications/categorias";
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
} from "@/lib/esquemas";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export function PostulacionesReclutador() {
  const parametros = useSearchParams();
  // Al llegar desde otro enlace del dashboard se aplican sus filtros.
  return <Listado key={parametros.toString()} parametros={parametros} />;
}

function Listado({ parametros }: { parametros: { get(nombre: string): string | null } }) {
  const t = useTexto();
  const idioma = useIdioma();
  const estadoInicial = parametros.get("estado") ?? "";
  const categoria = parametros.get("analisis");
  const [postulaciones, setPostulaciones] = useState<PostulacionReclutador[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [vacante, setVacante] = useState("");
  const [estado, setEstado] = useState<EstadoPostulacion | "">(
    Object.hasOwn(ETIQUETAS_ESTADO_POSTULACION, estadoInicial)
      ? (estadoInicial as EstadoPostulacion)
      : "",
  );

  useEffect(() => {
    const control = new AbortController();
    api<PostulacionReclutador[]>("/reclutador/postulaciones", { señal: control.signal })
      .then((datos) => {
        setPostulaciones(datos);
        setError(null);
      })
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, []);

  const filtradas = useMemo(
    () =>
      postulaciones?.filter(
        (p) => (!vacante || p.vacante_id === Number(vacante)) && (!estado || p.estado === estado),
      ) ?? null,
    [postulaciones, vacante, estado],
  );
  const filtros = useFiltrosPostulaciones(filtradas, {
    busqueda: parametros.get("q") ?? "",
    categoria: esCategoria(categoria) ? categoria : "",
  });
  const vacantes = useMemo(
    () => [...new Map((postulaciones ?? []).map((p) => [p.vacante_id, p])).values()],
    [postulaciones],
  );

  return (
    <>
      <Titulo
        descripcion={t("Todas las postulaciones a sus vacantes. Cambie el estado desde la lista.")}
      >
        {t("Postulaciones")}
      </Titulo>
      <BarraFiltros>
        <BusquedaPostulaciones filtros={filtros} />
        <Seleccion
          id="filtro-vacante"
          etiqueta={t("Vacante")}
          value={vacante}
          onChange={(e) => setVacante(e.target.value)}
        >
          <option value="">{t("Todas")}</option>
          {vacantes.map((p) => (
            <option key={p.vacante_id} value={p.vacante_id}>
              {cargoEnIdioma(p, idioma)}
            </option>
          ))}
        </Seleccion>
        <Seleccion
          id="filtro-estado"
          etiqueta={t("Estado")}
          value={estado}
          onChange={(e) => setEstado(e.target.value as EstadoPostulacion | "")}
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
      {!error && postulaciones === null && <Esqueleto filas={4} />}
      {postulaciones && filtros.visibles.length === 0 && (
        <EstadoVacio icono={<IconoUsuarios />}>
          {postulaciones.length === 0
            ? t("Todavía no hay postulaciones a sus vacantes.")
            : t("No hay postulaciones con estos filtros.")}
        </EstadoVacio>
      )}
      {filtros.visibles.length > 0 && (
        <>
          <CantidadPostulaciones cantidad={filtros.visibles.length} />
          <TablaPostulaciones
            conVacante
            postulaciones={filtros.visibles}
            onCambio={(nueva) =>
              setPostulaciones((actuales) =>
                (actuales ?? []).map((p) => (p.id === nueva.id ? nueva : p)),
              )
            }
          />
        </>
      )}
    </>
  );
}
