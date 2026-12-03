"use client";

/**
 * Sección de análisis del dashboard (T23): cuántas postulaciones hay en cada grupo y
 * cuáles son, el detalle por vacante y las habilidades más frecuentes. Es informativa:
 * dentro de cada grupo el orden es por fecha y la decisión es del reclutador.
 */

import Link from "next/link";
import { useMemo, useState, type ReactNode } from "react";

import { Contador } from "@/components/Contador";
import { IconoFlecha, IconoGrafico } from "@/components/iconos";
import { InsigniaPostulacion } from "@/components/insignias";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Esqueleto, Insignia, Spinner } from "@/components/ui";
import { NivelCoincidencia } from "@/features/analysis/components/PanelAnalisis";
import {
  CATEGORIAS,
  LISTA_CATEGORIAS,
  type Categoria,
} from "@/features/job-applications/categorias";
import { api, mensajeDeError } from "@/lib/api";
import type { PostulacionReclutador } from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

const MAXIMO_EN_LISTA = 6;
const MAXIMO_VACANTES = 6;
const MAXIMO_HABILIDADES = 8;
const NIVELES = ["alto", "medio", "bajo"] as const;

const porcentaje = (parte: number, total: number) =>
  total === 0 ? 0 : Math.round((parte / total) * 100);

/** Barra apilada decorativa: los números siempre están en texto al lado. */
function BarraNiveles({ conteos, alto = "h-3" }: { conteos: number[]; alto?: string }) {
  const total = conteos.reduce((a, b) => a + b, 0);
  return (
    <div
      aria-hidden="true"
      className={`flex gap-0.5 overflow-hidden rounded-full bg-slate-100 ${alto}`}
    >
      {total > 0 &&
        NIVELES.map((nivel, i) => (
          <div
            key={nivel}
            className={`barra-crece ${CATEGORIAS[nivel].color}`}
            style={
              {
                width: `${(conteos[i] / total) * 100}%`,
                "--retraso": `${150 + i * 120}ms`,
              } as React.CSSProperties
            }
          />
        ))}
    </div>
  );
}

function Subtitulo({ children }: { children: ReactNode }) {
  return <h3 className="font-titulos text-base font-semibold text-tinta">{children}</h3>;
}

function FilaPostulacion({
  postulacion: p,
  categoria,
  onCambio,
}: {
  postulacion: PostulacionReclutador;
  categoria: Categoria;
  onCambio: (p: PostulacionReclutador) => void;
}) {
  const t = useTexto();
  const idioma = useIdioma();
  const [reintentando, setReintentando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function reintentar() {
    setReintentando(true);
    setError(null);
    try {
      await api(`/reclutador/postulaciones/${p.id}/analisis/reintentar`, { metodo: "POST" });
      onCambio({ ...p, estado_analisis: "pendiente" });
    } catch (e) {
      setError(mensajeDeError(e));
      setReintentando(false);
    }
  }

  return (
    <li className="flex flex-wrap items-center gap-x-4 gap-y-2 rounded-xl px-3 py-3 transition-colors hover:bg-slate-50">
      <span
        aria-hidden="true"
        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-marca-100 text-sm font-semibold text-enlace-fuerte"
      >
        {p.nombre_candidato.slice(0, 1).toUpperCase()}
      </span>
      <div className="min-w-0 flex-1 basis-40">
        <Link
          href={`/reclutador/postulaciones/${p.id}`}
          className="font-medium [overflow-wrap:anywhere] text-tinta hover:text-enlace"
        >
          {p.nombre_candidato}
        </Link>
        <p className="text-xs text-slate-500">
          {cargoEnIdioma(p, idioma)} · {formatearFecha(p.fecha, idioma)}
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {categoria === "revisar" &&
          (p.nivel_coincidencia ? (
            <NivelCoincidencia nivel={p.nivel_coincidencia} />
          ) : (
            <Insignia tono="ambar">{t("Revisar perfil")}</Insignia>
          ))}
        <InsigniaPostulacion estado={p.estado} />
        {categoria === "error" && (
          <Boton
            variante="secundario"
            disabled={reintentando}
            onClick={reintentar}
            className="text-xs"
          >
            {reintentando && <Spinner className="h-3.5 w-3.5" />}
            <TextoFijo>Reintentar análisis</TextoFijo>
          </Boton>
        )}
      </div>
      {error && (
        <div className="basis-full">
          <Aviso tipo="error">{error}</Aviso>
        </div>
      )}
    </li>
  );
}

/** Grupos con su conteo; al elegir uno se listan sus postulaciones. */
function GruposDeAnalisis({
  conteos,
  postulaciones,
  onCambio,
}: {
  conteos: Record<Categoria, number>;
  postulaciones: PostulacionReclutador[];
  onCambio: (p: PostulacionReclutador) => void;
}) {
  const t = useTexto();
  const [elegida, setElegida] = useState<Categoria | null>(null);
  // Sin elección se muestra el primer grupo que tenga postulaciones.
  const activa = elegida ?? LISTA_CATEGORIAS.find((c) => conteos[c] > 0) ?? "alto";
  const lista = postulaciones.filter(CATEGORIAS[activa].incluye);

  return (
    <div className="flex flex-col gap-4">
      <div
        role="group"
        aria-label={t("Grupos de análisis")}
        className="grid grid-cols-2 gap-2 sm:grid-cols-3 xl:grid-cols-6"
      >
        {LISTA_CATEGORIAS.map((clave) => (
          <button
            key={clave}
            type="button"
            aria-pressed={clave === activa}
            onClick={() => setElegida(clave)}
            className={
              "flex min-h-24 flex-col justify-between gap-2 rounded-xl border p-3 text-left transition-all " +
              "duration-200 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 " +
              (clave === activa
                ? "border-marca-500 bg-marca-50 shadow-sm ring-1 ring-marca-500"
                : "border-slate-200 bg-superficie hover:border-marca-300")
            }
          >
            <span className="flex items-start gap-2 text-xs font-medium text-slate-600">
              <span
                aria-hidden="true"
                className={`mt-1 h-2 w-2 shrink-0 rounded-full ${CATEGORIAS[clave].color}`}
              />
              <TextoFijo bloque>{CATEGORIAS[clave].titulo}</TextoFijo>
            </span>
            <span className="font-titulos text-2xl font-semibold text-tinta">
              <Contador valor={conteos[clave]} />
            </span>
          </button>
        ))}
      </div>

      <div
        key={activa}
        aria-live="polite"
        className="animate-aparecer rounded-xl border border-slate-200/80 p-2"
      >
        <div className="flex flex-wrap items-center justify-between gap-2 px-3 pt-2 pb-1">
          <h3 className="text-sm font-semibold text-tinta">{t(CATEGORIAS[activa].titulo)}</h3>
          {lista.length > 0 && (
            <Link
              href={`/reclutador/postulaciones?analisis=${activa}`}
              className="group inline-flex min-h-11 items-center gap-1 text-sm font-medium text-enlace sm:min-h-8"
            >
              {t("Ver todas ({cantidad})", { cantidad: lista.length })}
              <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
          )}
        </div>
        {lista.length === 0 ? (
          <p className="px-3 py-6 text-center text-sm text-slate-500">
            {t("No hay postulaciones en este grupo.")}
          </p>
        ) : (
          <ul className="divide-y divide-slate-100">
            {lista.slice(0, MAXIMO_EN_LISTA).map((p) => (
              <FilaPostulacion key={p.id} postulacion={p} categoria={activa} onCambio={onCambio} />
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

/** Niveles de cada vacante con postulaciones. */
function AnalisisPorVacante({ postulaciones }: { postulaciones: PostulacionReclutador[] }) {
  const t = useTexto();
  const idioma = useIdioma();
  const vacantes = useMemo(() => {
    const grupos = new Map<number, PostulacionReclutador[]>();
    for (const p of postulaciones) {
      grupos.set(p.vacante_id, [...(grupos.get(p.vacante_id) ?? []), p]);
    }
    return [...grupos.values()].sort((a, b) => b.length - a.length);
  }, [postulaciones]);

  return (
    <div>
      <Subtitulo>{t("Por vacante")}</Subtitulo>
      <ul className="mt-3 flex flex-col gap-4">
        {vacantes.slice(0, MAXIMO_VACANTES).map((grupo) => {
          const conteos = NIVELES.map((n) => grupo.filter(CATEGORIAS[n].incluye).length);
          const sinNivel = grupo.length - conteos[0] - conteos[1] - conteos[2];
          return (
            <li key={grupo[0].vacante_id}>
              <div className="mb-1.5 flex items-baseline justify-between gap-3 text-sm">
                <Link
                  href={`/reclutador/vacantes/${grupo[0].vacante_id}/postulaciones`}
                  className="min-w-0 font-medium [overflow-wrap:anywhere] text-tinta hover:text-enlace"
                >
                  {cargoEnIdioma(grupo[0], idioma)}
                </Link>
                <span className="shrink-0 text-xs text-slate-500">
                  {grupo.length === 1
                    ? t("1 postulación")
                    : t("{cantidad} postulaciones", { cantidad: grupo.length })}
                </span>
              </div>
              <BarraNiveles conteos={conteos} alto="h-2" />
              <p className="mt-1.5 text-xs text-slate-600">
                {t("Alta: {alta} · Media: {media} · Baja: {baja} · Sin nivel: {sin}", {
                  alta: conteos[0],
                  media: conteos[1],
                  baja: conteos[2],
                  sin: sinNivel,
                })}
              </p>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

/** Habilidades que más aparecen en los análisis completados. */
function HabilidadesFrecuentes({ postulaciones }: { postulaciones: PostulacionReclutador[] }) {
  const t = useTexto();
  const idioma = useIdioma();
  const habilidades = useMemo(() => {
    const conteos = new Map<string, number>();
    for (const p of postulaciones) {
      const enSuIdioma =
        idioma === "en" && p.habilidades_detectadas_en.length > 0
          ? p.habilidades_detectadas_en
          : p.habilidades_detectadas;
      for (const h of new Set(enSuIdioma.map((h) => h.toLowerCase()))) {
        conteos.set(h, (conteos.get(h) ?? 0) + 1);
      }
    }
    return [...conteos]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, MAXIMO_HABILIDADES);
  }, [postulaciones, idioma]);
  if (habilidades.length === 0) return null;
  const maximo = habilidades[0][1];

  return (
    <div>
      <Subtitulo>{t("Habilidades más frecuentes")}</Subtitulo>
      <ul className="mt-3 flex flex-col gap-1">
        {habilidades.map(([habilidad, cantidad], i) => (
          <li key={habilidad}>
            <Link
              href={`/reclutador/postulaciones?q=${encodeURIComponent(habilidad)}`}
              className="group block rounded-lg px-2 py-1.5 transition-colors hover:bg-slate-50"
            >
              <span className="flex justify-between gap-3 text-sm">
                <span className="[overflow-wrap:anywhere] text-slate-700 group-hover:text-enlace">
                  {habilidad}
                </span>
                <span className="font-semibold text-tinta tabular-nums">{cantidad}</span>
              </span>
              <span aria-hidden="true" className="mt-1 block h-1.5 rounded-full bg-slate-100">
                <span
                  className="barra-crece block h-full rounded-full bg-marca-500"
                  style={
                    {
                      width: `${(cantidad / maximo) * 100}%`,
                      "--retraso": `${i * 60}ms`,
                    } as React.CSSProperties
                  }
                />
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function AnalisisDashboard({
  postulaciones,
  onCambio,
}: {
  /** null mientras cargan. */
  postulaciones: PostulacionReclutador[] | null;
  onCambio: (p: PostulacionReclutador) => void;
}) {
  const t = useTexto();
  const conteos = useMemo(
    () =>
      Object.fromEntries(
        LISTA_CATEGORIAS.map((c) => [
          c,
          (postulaciones ?? []).filter(CATEGORIAS[c].incluye).length,
        ]),
      ) as Record<Categoria, number>,
    [postulaciones],
  );
  const niveles = NIVELES.map((n) => conteos[n]);
  const completados = niveles[0] + niveles[1] + niveles[2];

  return (
    <section
      aria-labelledby="titulo-analisis"
      className="entrada flex flex-col gap-6 rounded-2xl border border-slate-200/80 bg-superficie p-4 shadow-[0_1px_2px_rgb(15_42_61/0.04)] sm:p-6"
      style={{ "--retraso": "140ms" } as React.CSSProperties}
    >
      <div className="flex items-center justify-between gap-3">
        <div>
          <h2
            id="titulo-analisis"
            className="text-sm font-medium tracking-wide text-slate-500 uppercase"
          >
            {t("Análisis")}
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            {t("El análisis es un apoyo: la decisión sobre cada postulación es suya.")}
          </p>
        </div>
        <span className="rounded-lg bg-marca-50 p-2 text-enlace">
          <IconoGrafico />
        </span>
      </div>

      {postulaciones === null ? (
        <Esqueleto filas={2} />
      ) : (
        <>
          <div>
            <p className="mb-2 text-sm text-slate-600">
              {t("{completados} de {total} análisis completados ({porcentaje} %)", {
                completados,
                total: postulaciones.length,
                porcentaje: porcentaje(completados, postulaciones.length),
              })}
            </p>
            <BarraNiveles conteos={niveles} />
            <ul className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-600">
              {NIVELES.map((nivel, i) => (
                <li key={nivel} className="inline-flex items-center gap-1.5">
                  <span
                    aria-hidden="true"
                    className={`h-2 w-2 rounded-full ${CATEGORIAS[nivel].color}`}
                  />
                  {t(CATEGORIAS[nivel].titulo)}: {porcentaje(niveles[i], completados)} %
                </li>
              ))}
            </ul>
          </div>
          <GruposDeAnalisis conteos={conteos} postulaciones={postulaciones} onCambio={onCambio} />
          {postulaciones.length > 0 && (
            <div className="grid gap-8 lg:grid-cols-2">
              <AnalisisPorVacante postulaciones={postulaciones} />
              <HabilidadesFrecuentes postulaciones={postulaciones} />
            </div>
          )}
        </>
      )}
    </section>
  );
}
