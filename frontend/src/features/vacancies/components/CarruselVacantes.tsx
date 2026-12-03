"use client";

/**
 * Carrusel de la página de inicio con las vacantes publicadas más recientes (RF-07).
 *
 * Es público: cada tarjeta lleva al registro o, si hay sesión de candidato, a la vacante.
 * No avanza solo; se mueve con los botones,
 * con el dedo o con el teclado. Si no hay vacantes o la API no responde, no se muestra.
 */

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { IconoFlecha, IconoFlechaIzquierda } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { datosDelResumen } from "@/features/vacancies/components/ResumenOferta";
import { api } from "@/lib/api";
import type { VacanteDestacada } from "@/lib/esquemas";
import { enIdioma } from "@/lib/ofertas";
import type { Rol } from "@/lib/rutas";
import { useIdioma, useTexto } from "@/lib/useTexto";

const MAXIMO = 5;
const ANCHO_TARJETA = "w-[85%] shrink-0 snap-start sm:w-80";
const ESTILO_FLECHA =
  "inline-flex h-11 w-11 items-center justify-center rounded-full border border-slate-300 " +
  "bg-superficie text-slate-700 shadow-xs transition-colors hover:border-marca-300 " +
  "hover:bg-marca-50 hover:text-enlace disabled:pointer-events-none disabled:opacity-40";

function TarjetaVacante({
  vacante: original,
  rol,
}: {
  vacante: VacanteDestacada;
  rol: Rol | null;
}) {
  const t = useTexto();
  const vacante = enIdioma(original, useIdioma());
  // El equipo de selección la ve, pero no se postula.
  const destino =
    rol === null ? "/registro" : rol === "candidato" ? `/vacantes/${vacante.id}` : null;
  const datos = datosDelResumen(vacante).filter((d) => d.valor);
  return (
    <article className="group relative flex h-full flex-col rounded-2xl border border-slate-200/80 bg-superficie p-5 shadow-[0_1px_2px_rgb(15_42_61/0.04)] transition-all duration-200 hover:-translate-y-0.5 hover:border-marca-300 hover:shadow-lg hover:shadow-marca-900/[0.06]">
      <h3 className="text-lg font-semibold text-tinta">
        {/* El enlace cubre toda la tarjeta. */}
        {destino ? (
          <Link
            href={destino}
            className="rounded-sm group-hover:text-enlace after:absolute after:inset-0 after:rounded-2xl"
          >
            {vacante.cargo}
          </Link>
        ) : (
          vacante.cargo
        )}
      </h3>
      <p className="mt-1.5 line-clamp-3 text-sm leading-relaxed text-slate-600">
        {vacante.descripcion}
      </p>
      {datos.length > 0 && (
        <ul aria-label={t("Resumen")} className="mt-4 flex flex-col gap-1.5 text-sm text-slate-700">
          {datos.map(({ titulo, Icono, valor }) => (
            <li key={titulo} className="flex items-center gap-2">
              <Icono className="h-4 w-4 shrink-0 text-enlace" />
              <span className="sr-only">{t(titulo)}: </span>
              {t(valor ?? "")}
            </li>
          ))}
        </ul>
      )}
      {destino && (
        <p className="mt-auto inline-flex items-center gap-1 pt-5 text-sm font-semibold text-enlace">
          <TextoFijo>{rol ? "Ver vacante" : "Regístrese para postularse"}</TextoFijo>
          <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
        </p>
      )}
    </article>
  );
}

export function CarruselVacantes({ rol = null }: { rol?: Rol | null }) {
  const t = useTexto();
  const lista = useRef<HTMLUListElement>(null);
  const [vacantes, setVacantes] = useState<VacanteDestacada[] | null>(null);
  const [posicion, setPosicion] = useState({ actual: 0, inicio: true, fin: false });

  useEffect(() => {
    const control = new AbortController();
    api<VacanteDestacada[]>("/vacantes/destacadas", { señal: control.signal })
      .then((datos) => setVacantes(datos.slice(0, MAXIMO)))
      .catch(() => {
        // Es contenido promocional: si falla, la página de inicio sigue sin él.
        if (!control.signal.aborted) setVacantes([]);
      });
    return () => control.abort();
  }, []);

  const total = vacantes?.length ?? 0;

  useEffect(() => {
    const elemento = lista.current;
    if (!elemento || total === 0) return;

    function medir() {
      if (!elemento) return;
      const { scrollLeft, scrollWidth, clientWidth } = elemento;
      const paso = scrollWidth / total;
      const fin = scrollLeft + clientWidth >= scrollWidth - 4;
      const inicio = scrollLeft <= 4;
      setPosicion({
        actual: fin && !inicio ? total - 1 : Math.round(scrollLeft / paso),
        inicio,
        fin,
      });
    }

    medir();
    elemento.addEventListener("scroll", medir, { passive: true });
    window.addEventListener("resize", medir);
    return () => {
      elemento.removeEventListener("scroll", medir);
      window.removeEventListener("resize", medir);
    };
  }, [total]);

  function mover(direccion: 1 | -1) {
    const elemento = lista.current;
    if (!elemento) return;
    // "auto" deja que el CSS decida la animación (respeta "reducir movimiento").
    elemento.scrollBy?.({ left: direccion * (elemento.scrollWidth / total) });
  }

  if (vacantes?.length === 0) return null;

  return (
    <section
      aria-labelledby="titulo-vacantes"
      aria-roledescription="carrusel"
      className="revelar mx-auto max-w-6xl px-4 pb-16"
    >
      <div className="flex items-end justify-between gap-4">
        <div>
          <h2 id="titulo-vacantes" className="text-2xl font-semibold text-tinta sm:text-3xl">
            {t("Vacantes recientes")}
          </h2>
          <p className="mt-1.5 text-sm text-slate-600">
            {rol
              ? t("Las últimas ofertas publicadas.")
              : t("Cree su cuenta gratis y postúlese con su hoja de vida.")}
          </p>
        </div>
        {vacantes && (
          <div className="hidden gap-2 sm:flex">
            <button
              type="button"
              aria-label={t("Vacantes anteriores")}
              onClick={() => mover(-1)}
              disabled={posicion.inicio}
              className={ESTILO_FLECHA}
            >
              <IconoFlechaIzquierda />
            </button>
            <button
              type="button"
              aria-label={t("Vacantes siguientes")}
              onClick={() => mover(1)}
              disabled={posicion.fin}
              className={ESTILO_FLECHA}
            >
              <IconoFlecha />
            </button>
          </div>
        )}
      </div>

      {vacantes === null ? (
        <div
          role="status"
          aria-label={t("Cargando vacantes")}
          className="mt-6 flex gap-4 overflow-hidden"
        >
          {Array.from({ length: 4 }, (_, i) => (
            <div
              key={i}
              className={`${ANCHO_TARJETA} h-72 rounded-2xl border border-slate-200/80 bg-superficie p-5`}
            >
              <div className="esqueleto h-5 w-2/3" />
              <div className="esqueleto mt-4 h-3 w-full" />
              <div className="esqueleto mt-2 h-3 w-5/6" />
            </div>
          ))}
        </div>
      ) : (
        <>
          <ul
            ref={lista}
            className="sin-barra -mx-4 mt-4 flex snap-x snap-mandatory scroll-px-4 gap-4 overflow-x-auto scroll-smooth px-4 py-2"
          >
            {vacantes.map((vacante) => (
              <li key={vacante.id} className={ANCHO_TARJETA}>
                <TarjetaVacante vacante={vacante} rol={rol} />
              </li>
            ))}
          </ul>
          <div aria-hidden="true" className="mt-4 flex justify-center gap-2 sm:hidden">
            {vacantes.map((vacante, i) => (
              <span
                key={vacante.id}
                className={`h-2 rounded-full transition-all duration-200 ${
                  i === posicion.actual ? "w-6 bg-marca-600" : "w-2 bg-slate-300"
                }`}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}
