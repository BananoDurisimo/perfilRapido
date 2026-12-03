"use client";

/** Búsqueda, filtro por análisis y orden que comparten las listas de postulaciones. */

import { useDeferredValue, useMemo, useState } from "react";

import { IconoBuscar } from "@/components/iconos";
import { ESTILO_FILTRO, Seleccion } from "@/components/ui";
import {
  CATEGORIAS,
  LISTA_CATEGORIAS,
  type Categoria,
} from "@/features/job-applications/categorias";
import type { PostulacionReclutador } from "@/lib/esquemas";
import { coincideBusqueda, normalizar } from "@/lib/ofertas";
import { useTexto } from "@/lib/useTexto";

/** Solo por fecha o por nombre: el sistema no ordena por nivel de coincidencia. */
export type Orden = "recientes" | "antiguas" | "nombre";

const COMPARAR: Record<Orden, (a: PostulacionReclutador, b: PostulacionReclutador) => number> = {
  recientes: (a, b) => Date.parse(b.fecha) - Date.parse(a.fecha),
  antiguas: (a, b) => Date.parse(a.fecha) - Date.parse(b.fecha),
  nombre: (a, b) => a.nombre_candidato.localeCompare(b.nombre_candidato, "es"),
};

export function useFiltrosPostulaciones(
  postulaciones: PostulacionReclutador[] | null,
  inicial: { busqueda?: string; categoria?: Categoria | "" } = {},
) {
  const [busqueda, setBusqueda] = useState(inicial.busqueda ?? "");
  const [categoria, setCategoria] = useState<Categoria | "">(inicial.categoria ?? "");
  const [orden, setOrden] = useState<Orden>("recientes");
  const buscado = useDeferredValue(busqueda).trim();

  const visibles = useMemo(
    () =>
      (postulaciones ?? [])
        .filter(
          (p) =>
            (!categoria || CATEGORIAS[categoria].incluye(p)) &&
            (!buscado ||
              coincideBusqueda(
                normalizar(
                  [
                    p.nombre_candidato,
                    p.cargo,
                    ...Object.values(p.cargo_traducido ?? {}),
                    ...p.habilidades_detectadas,
                    ...p.habilidades_detectadas_en,
                  ].join(" \n "),
                ),
                buscado,
              )),
        )
        .sort(COMPARAR[orden]),
    [postulaciones, categoria, buscado, orden],
  );

  return { visibles, busqueda, setBusqueda, categoria, setCategoria, orden, setOrden };
}

type Filtros = ReturnType<typeof useFiltrosPostulaciones>;

export function BusquedaPostulaciones({ filtros }: { filtros: Filtros }) {
  const t = useTexto();
  return (
    <div className="col-span-full flex min-w-0 flex-col gap-1.5 sm:basis-full">
      <label htmlFor="buscar-postulacion" className="text-sm font-medium text-slate-700">
        {t("Buscar")}
      </label>
      <div className="group relative">
        <IconoBuscar className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400 transition-colors group-focus-within:text-enlace" />
        <input
          id="buscar-postulacion"
          type="search"
          maxLength={100}
          autoComplete="off"
          value={filtros.busqueda}
          onChange={(e) => filtros.setBusqueda(e.target.value)}
          placeholder={t("Candidato, vacante o habilidad")}
          className={`${ESTILO_FILTRO} pl-9 sm:w-full`}
        />
      </div>
    </div>
  );
}

export function FiltroAnalisis({ filtros }: { filtros: Filtros }) {
  const t = useTexto();
  return (
    <Seleccion
      id="filtro-nivel"
      etiqueta={t("Análisis")}
      value={filtros.categoria}
      onChange={(e) => filtros.setCategoria(e.target.value as Categoria | "")}
    >
      <option value="">{t("Todos")}</option>
      {LISTA_CATEGORIAS.map((clave) => (
        <option key={clave} value={clave}>
          {t(CATEGORIAS[clave].titulo)}
        </option>
      ))}
    </Seleccion>
  );
}

export function OrdenPostulaciones({ filtros }: { filtros: Filtros }) {
  const t = useTexto();
  return (
    <Seleccion
      id="orden"
      etiqueta={t("Ordenar por")}
      value={filtros.orden}
      onChange={(e) => filtros.setOrden(e.target.value as Orden)}
    >
      <option value="recientes">{t("Más recientes")}</option>
      <option value="antiguas">{t("Más antiguas")}</option>
      <option value="nombre">{t("Nombre del candidato")}</option>
    </Seleccion>
  );
}

export function CantidadPostulaciones({ cantidad }: { cantidad: number }) {
  const t = useTexto();
  return (
    <p aria-live="polite" className="mb-3 text-sm text-slate-600">
      {cantidad === 1 ? t("1 postulación") : t("{cantidad} postulaciones", { cantidad })}
    </p>
  );
}
