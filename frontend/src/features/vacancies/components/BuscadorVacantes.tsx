"use client";

/**
 * Vacantes publicadas (T21: RF-07): lista con búsqueda a la izquierda y, a la derecha,
 * toda la información de la vacante elegida. La lista llega ordenada por afinidad con el
 * perfil y se filtra en el navegador a medida que se escribe. Con hoja de vida, por
 * defecto muestra solo las vacantes relacionadas con ella (las que la API marca como
 * recomendadas); el candidato puede ver todas con un clic.
 *
 * Va en el layout de /vacantes para que la lista, la búsqueda y la posición se conserven
 * al pasar de una vacante a otra. En pantallas pequeñas se ve una cosa a la vez: la lista
 * en /vacantes y el detalle en /vacantes/<id>.
 */

import Link from "next/link";
import { useSelectedLayoutSegment } from "next/navigation";
import {
  createContext,
  useContext,
  useDeferredValue,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { IconoBuscar, IconoMaletin } from "@/components/iconos";
import { Aviso, ESTILO_FILTRO, EstadoVacio, Esqueleto, Titulo } from "@/components/ui";
import { FichaVacante } from "@/features/vacancies/components/FichaVacante";
import { InsigniaRecomendada } from "@/features/vacancies/components/InsigniaRecomendada";
import { datosDelResumen } from "@/features/vacancies/components/ResumenOferta";
import type { Vacante } from "@/lib/esquemas";
import { coincideBusqueda, enIdioma, textoBuscable } from "@/lib/ofertas";
import { useConsulta } from "@/lib/useConsulta";
import { useIdioma, useTexto } from "@/lib/useTexto";

type Listado = { todas: Vacante[]; visibles: Vacante[] };

const VacantesListadas = createContext<Listado | null>(null);

/** Vacantes cargadas y las que coinciden con la búsqueda, o null mientras cargan. */
export const useVacantesListadas = () => useContext(VacantesListadas);

/** Detalle que se ve a la derecha en /vacantes, antes de elegir: la primera de la lista. */
export function PrimeraVacante() {
  const primera = useVacantesListadas()?.visibles[0];
  return primera ? <FichaVacante key={primera.id} vacante={primera} /> : null;
}

function ElementoLista({
  vacante: original,
  elegida,
  retraso,
  insignia,
}: {
  vacante: Vacante;
  elegida: "si" | "por-defecto" | "no";
  retraso: number;
  /** En la vista de relacionadas todas lo son: la marca sobra. */
  insignia: boolean;
}) {
  const t = useTexto();
  const vacante = enIdioma(original, useIdioma());
  const marcada =
    elegida === "si"
      ? "border-marca-500 ring-1 ring-marca-500"
      : elegida === "por-defecto"
        ? // Solo en pantallas grandes se ve a la derecha la primera de la lista.
          "border-slate-200/80 lg:border-marca-500 lg:ring-1 lg:ring-marca-500"
        : "border-slate-200/80";
  return (
    <div
      className={`entrada relative rounded-2xl border bg-superficie p-4 shadow-[0_1px_2px_rgb(15_42_61/0.04)] transition-all duration-200 hover:-translate-y-0.5 hover:border-marca-300 hover:shadow-md ${marcada}`}
      style={{ "--retraso": `${retraso}ms` } as React.CSSProperties}
    >
      {insignia && vacante.recomendada && (
        <p className="mb-1.5">
          <InsigniaRecomendada />
        </p>
      )}
      <h2 className="text-base font-semibold [overflow-wrap:anywhere] text-tinta">
        {/* El enlace cubre toda la tarjeta. */}
        <Link
          href={`/vacantes/${vacante.id}`}
          aria-current={elegida === "si" ? "page" : undefined}
          className="rounded-sm after:absolute after:inset-0 after:rounded-2xl hover:text-enlace"
        >
          {vacante.cargo}
        </Link>
      </h2>
      <p className="mt-1 line-clamp-2 text-sm leading-relaxed text-slate-600">
        {vacante.descripcion}
      </p>
      <ul aria-label={t("Resumen")} className="mt-2.5 flex flex-wrap gap-1.5">
        {datosDelResumen(vacante)
          .filter((d) => d.valor)
          .map(({ titulo, valor }) => (
            <li
              key={titulo}
              className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700"
            >
              <span className="sr-only">{t(titulo)}: </span>
              {t(valor ?? "")}
            </li>
          ))}
      </ul>
    </div>
  );
}

export function BuscadorVacantes({ children }: { children?: ReactNode }) {
  const t = useTexto();
  const segmento = useSelectedLayoutSegment();
  const enDetalle = segmento !== null;
  const detalle = useRef<HTMLElement>(null);
  const [busqueda, setBusqueda] = useState("");
  const [alcance, setAlcance] = useState<"relacionadas" | "todas">("relacionadas");
  const { datos: vacantes, error } = useConsulta<Vacante[]>("/vacantes");

  // Cada vacante se lee desde el principio: la posición era la de la lista o la anterior.
  useEffect(() => {
    if (segmento === null) return;
    if (detalle.current) detalle.current.scrollTop = 0;
    if (window.matchMedia?.("(width < 64rem)").matches) {
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }, [segmento]);

  // La lista se filtra sin frenar la escritura, aunque haya muchas vacantes.
  const buscado = useDeferredValue(busqueda).trim();
  // Sin hoja de vida, o si ninguna se parece a ella, no hay filtro: se ven todas.
  const relacionadas = useMemo(() => vacantes?.filter((v) => v.recomendada) ?? [], [vacantes]);
  const filtrando = alcance === "relacionadas" && relacionadas.length > 0;
  const base = filtrando ? relacionadas : vacantes;
  const indice = useMemo(
    () => base?.map((vacante) => ({ vacante, texto: textoBuscable(vacante) })),
    [base],
  );
  const listado = useMemo<Listado | null>(
    () =>
      vacantes && indice
        ? {
            todas: vacantes,
            visibles: buscado
              ? indice.filter((v) => coincideBusqueda(v.texto, buscado)).map((v) => v.vacante)
              : (base ?? vacantes),
          }
        : null,
    [vacantes, base, indice, buscado],
  );
  const visibles = listado?.visibles;
  const hayRecomendadas = visibles?.some((v) => v.recomendada) ?? false;
  const ESTILO_ALCANCE =
    "inline-flex min-h-11 flex-1 items-center justify-center rounded-lg px-3 text-sm font-semibold " +
    "transition-colors duration-200 sm:min-h-9 sm:flex-none";

  return (
    <VacantesListadas.Provider value={listado}>
      <div className={enDetalle ? "hidden lg:block" : undefined}>
        <Titulo
          descripcion={t("Explore las oportunidades disponibles y postúlese con su hoja de vida.")}
        >
          {t("Vacantes publicadas")}
        </Titulo>
        <form
          role="search"
          onSubmit={(evento) => evento.preventDefault()}
          className="mb-6 flex flex-col gap-2"
        >
          <label htmlFor="q" className="sr-only">
            {t("Buscar por palabra clave")}
          </label>
          <div className="group relative">
            <IconoBuscar className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400 transition-colors group-focus-within:text-enlace" />
            <input
              id="q"
              name="q"
              type="search"
              maxLength={100}
              autoComplete="off"
              value={busqueda}
              onChange={(evento) => setBusqueda(evento.target.value)}
              placeholder={t("Cargo, habilidad o palabra clave")}
              className={`${ESTILO_FILTRO} pl-10 sm:min-h-12 sm:w-full`}
            />
          </div>
          <p aria-live="polite" className="min-h-5 text-sm text-slate-600">
            {visibles &&
              (visibles.length === 1
                ? t("1 vacante")
                : t("{cantidad} vacantes", { cantidad: visibles.length }))}
            {filtrando && <> · {t("Relacionadas con su hoja de vida")}</>}
            {!filtrando && hayRecomendadas && !buscado && (
              <> · {t("Primero, las que más encajan con su perfil")}</>
            )}
          </p>
          {relacionadas.length > 0 && vacantes && (
            <div
              role="group"
              aria-label={t("Qué vacantes mostrar")}
              className="flex gap-1 rounded-xl border border-slate-200 bg-slate-50 p-1 sm:self-start"
            >
              {(
                [
                  [
                    "relacionadas",
                    t("Relacionadas con mi hoja de vida ({cantidad})", {
                      cantidad: relacionadas.length,
                    }),
                  ],
                  ["todas", t("Todas ({cantidad})", { cantidad: vacantes.length })],
                ] as const
              ).map(([valor, texto]) => (
                <button
                  key={valor}
                  type="button"
                  aria-pressed={alcance === valor}
                  onClick={() => setAlcance(valor)}
                  className={`${ESTILO_ALCANCE} ${alcance === valor ? "bg-superficie text-enlace shadow-sm ring-1 ring-slate-200" : "text-slate-600 hover:text-tinta"}`}
                >
                  {texto}
                </button>
              ))}
            </div>
          )}
        </form>
      </div>

      <div className="grid gap-5 lg:grid-cols-[minmax(0,23rem)_minmax(0,1fr)] lg:items-start">
        <section
          aria-label={t("Lista de vacantes")}
          className={enDetalle ? "hidden lg:block" : undefined}
        >
          {error && <Aviso tipo="error">{error}</Aviso>}
          {!error && vacantes === null && <Esqueleto filas={4} />}
          {visibles?.length === 0 && (
            <EstadoVacio icono={<IconoMaletin />}>
              {buscado
                ? t("No hay vacantes publicadas que coincidan con “{busqueda}”.", {
                    busqueda: buscado,
                  })
                : t("Por ahora no hay vacantes publicadas.")}
              {filtrando && (
                <>
                  {" "}
                  <button
                    type="button"
                    onClick={() => setAlcance("todas")}
                    className="font-medium text-enlace underline-offset-2 hover:underline"
                  >
                    {t("Buscar en todas las vacantes")}
                  </button>
                </>
              )}
            </EstadoVacio>
          )}
          <ul className="flex flex-col gap-3">
            {visibles?.map((vacante, i) => (
              <li key={vacante.id}>
                <ElementoLista
                  vacante={vacante}
                  retraso={Math.min(i, 8) * 40}
                  insignia={!filtrando}
                  elegida={
                    segmento === String(vacante.id)
                      ? "si"
                      : !enDetalle && i === 0
                        ? "por-defecto"
                        : "no"
                  }
                />
              </li>
            ))}
          </ul>
        </section>
        <section
          ref={detalle}
          aria-label={t("Información de la vacante")}
          className={`min-w-0 lg:sticky lg:top-20 lg:max-h-[calc(100dvh-6rem)] lg:overflow-y-auto lg:rounded-2xl ${enDetalle ? "" : "hidden lg:block"}`}
        >
          {children}
        </section>
      </div>
    </VacantesListadas.Provider>
  );
}
