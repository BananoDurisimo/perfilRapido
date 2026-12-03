"use client";

/** Dashboard del reclutador: resumen de vacantes, postulaciones y análisis (T23). */

import Link from "next/link";
import { useEffect, useState, type ReactNode } from "react";

import { Contador } from "@/components/Contador";
import { IconoFlecha, IconoMaletin, IconoUsuarios } from "@/components/iconos";
import { InsigniaPostulacion } from "@/components/insignias";
import { Aviso, Esqueleto, Titulo } from "@/components/ui";
import { AnalisisDashboard } from "@/features/vacancies/components/AnalisisDashboard";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type EstadoPostulacion,
  type PostulacionReclutador,
} from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { cargoEnIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export type Resumen = {
  vacantes_por_estado: Record<string, number>;
  postulaciones_por_estado: Record<string, number>;
  analisis_por_nivel: Record<string, number>;
  analisis_pendientes: number;
  analisis_con_error: number;
  perfiles_en_revision: number;
};

const RECIENTES = 5;
const SEMANA_MS = 7 * 24 * 60 * 60 * 1000;

const sumar = (conteos: Record<string, number>) =>
  Object.values(conteos).reduce((a, b) => a + b, 0);

const COLOR_ESTADO: Record<EstadoPostulacion, string> = {
  recibida: "bg-sky-500",
  en_revision: "bg-amber-400",
  seleccionada: "bg-emerald-500",
  no_seleccionada: "bg-slate-400",
};

const VACANTES = [
  { estado: "publicada", titulo: "Publicadas", color: "bg-emerald-500" },
  { estado: "borrador", titulo: "Borradores", color: "bg-slate-400" },
  { estado: "cerrada", titulo: "Cerradas", color: "bg-red-400" },
] as const;

function TarjetaResumen({
  titulo,
  icono,
  retraso,
  className = "",
  children,
}: {
  titulo: string;
  icono: ReactNode;
  retraso: number;
  className?: string;
  children: ReactNode;
}) {
  return (
    <section
      className={`entrada flex flex-col rounded-2xl border border-slate-200/80 bg-superficie p-4 shadow-[0_1px_2px_rgb(15_42_61/0.04)] transition-shadow duration-200 hover:shadow-md sm:p-6 ${className}`}
      style={{ "--retraso": `${retraso}ms` } as React.CSSProperties}
    >
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-sm font-medium tracking-wide text-slate-500 uppercase">{titulo}</h2>
        <span className="rounded-lg bg-marca-50 p-2 text-enlace">{icono}</span>
      </div>
      {children}
    </section>
  );
}

function Total({ valor }: { valor: number }) {
  return (
    <p className="mb-3 text-4xl font-semibold tracking-tight text-tinta">
      <Contador valor={valor} />
    </p>
  );
}

/** Conteo con su proporción; si tiene destino, abre la lista filtrada. */
function Barra({
  etiqueta,
  valor,
  total,
  color,
  href,
  retraso,
}: {
  etiqueta: string;
  valor: number;
  total: number;
  color: string;
  href?: string;
  retraso: number;
}) {
  const proporcion = total === 0 ? 0 : (valor / total) * 100;
  const contenido = (
    <>
      <span className="flex justify-between gap-3 text-sm">
        <span className="text-slate-600 group-hover:text-enlace">{etiqueta}</span>
        <span className="whitespace-nowrap">
          <strong className="font-semibold text-tinta tabular-nums">{valor}</strong>{" "}
          <span className="inline-block w-12 text-right text-xs text-slate-500 tabular-nums">
            {Math.round(proporcion)} %
          </span>
        </span>
      </span>
      <span
        aria-hidden="true"
        className="mt-1.5 block h-1.5 overflow-hidden rounded-full bg-slate-100"
      >
        <span
          className={`barra-crece block h-full rounded-full ${color}`}
          style={{ width: `${proporcion}%`, "--retraso": `${retraso}ms` } as React.CSSProperties}
        />
      </span>
    </>
  );
  return (
    <li>
      {href ? (
        <Link
          href={href}
          className="group -mx-2 block rounded-lg px-2 py-2 transition-colors hover:bg-slate-50"
        >
          {contenido}
        </Link>
      ) : (
        <div className="py-2">{contenido}</div>
      )}
    </li>
  );
}

const ENLACE =
  "group mt-auto inline-flex items-center gap-1 self-start pt-4 text-sm font-medium text-enlace";

function Flecha() {
  return <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />;
}

/** Últimas postulaciones recibidas y cuántas llegaron esta semana. */
function PostulacionesRecientes({ postulaciones }: { postulaciones: PostulacionReclutador[] }) {
  const t = useTexto();
  const idioma = useIdioma();
  const [ahora] = useState(() => Date.now());
  const nuevas = postulaciones.filter((p) => ahora - Date.parse(p.fecha) < SEMANA_MS).length;
  return (
    <div className="min-w-0">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-tinta">{t("Más recientes")}</h3>
        <span className="rounded-full bg-marca-50 px-2.5 py-0.5 text-xs font-medium text-enlace ring-1 ring-marca-200 ring-inset">
          {nuevas === 1
            ? t("1 nueva esta semana")
            : t("{cantidad} nuevas esta semana", { cantidad: nuevas })}
        </span>
      </div>
      {postulaciones.length === 0 ? (
        <p className="py-6 text-center text-sm text-slate-500">
          {t("Todavía no hay postulaciones a sus vacantes.")}
        </p>
      ) : (
        <ul className="mt-2 divide-y divide-slate-100">
          {postulaciones.slice(0, RECIENTES).map((p) => (
            <li key={p.id}>
              <Link
                href={`/reclutador/postulaciones/${p.id}`}
                className="group -mx-2 flex items-center justify-between gap-3 rounded-lg px-2 py-2.5 transition-colors hover:bg-slate-50"
              >
                <span className="min-w-0">
                  <span className="block truncate text-sm font-medium text-tinta group-hover:text-enlace">
                    {p.nombre_candidato}
                  </span>
                  <span className="block truncate text-xs text-slate-500">
                    {cargoEnIdioma(p, idioma)} · {formatearFecha(p.fecha, idioma)}
                  </span>
                </span>
                <span className="shrink-0">
                  <InsigniaPostulacion estado={p.estado} />
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function DashboardReclutador() {
  const t = useTexto();
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [postulaciones, setPostulaciones] = useState<PostulacionReclutador[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    const fallar = (e: unknown) => {
      if (!control.signal.aborted) setError(mensajeDeError(e));
    };
    api<Resumen>("/reclutador/resumen", { señal: control.signal }).then(setResumen).catch(fallar);
    api<PostulacionReclutador[]>("/reclutador/postulaciones", { señal: control.signal })
      .then(setPostulaciones)
      .catch(fallar);
    return () => control.abort();
  }, []);

  const totalVacantes = resumen ? sumar(resumen.vacantes_por_estado) : 0;
  const totalPostulaciones = resumen ? sumar(resumen.postulaciones_por_estado) : 0;

  return (
    <>
      <Titulo descripcion={t("Estado general de sus vacantes, postulaciones y análisis.")}>
        {t("Resumen")}
      </Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resumen && <Esqueleto filas={3} />}
      {resumen && (
        <div className="grid gap-4 lg:grid-cols-3">
          <TarjetaResumen titulo={t("Vacantes")} icono={<IconoMaletin />} retraso={0}>
            <Total valor={totalVacantes} />
            <ul>
              {VACANTES.map(({ estado, titulo, color }, i) => (
                <Barra
                  key={estado}
                  etiqueta={t(titulo)}
                  valor={resumen.vacantes_por_estado[estado] ?? 0}
                  total={totalVacantes}
                  color={color}
                  retraso={i * 80}
                />
              ))}
            </ul>
            <Link href="/reclutador/vacantes" className={ENLACE}>
              {t("Gestionar vacantes")}
              <Flecha />
            </Link>
          </TarjetaResumen>
          <TarjetaResumen
            titulo={t("Postulaciones")}
            icono={<IconoUsuarios />}
            retraso={70}
            className="lg:col-span-2"
          >
            <div className="grid gap-6 sm:grid-cols-2">
              <div>
                <Total valor={totalPostulaciones} />
                <ul>
                  {(Object.keys(ETIQUETAS_ESTADO_POSTULACION) as EstadoPostulacion[]).map(
                    (estado, i) => (
                      <Barra
                        key={estado}
                        etiqueta={t(ETIQUETAS_ESTADO_POSTULACION[estado])}
                        valor={resumen.postulaciones_por_estado[estado] ?? 0}
                        total={totalPostulaciones}
                        color={COLOR_ESTADO[estado]}
                        href={`/reclutador/postulaciones?estado=${estado}`}
                        retraso={i * 80}
                      />
                    ),
                  )}
                </ul>
              </div>
              {postulaciones && <PostulacionesRecientes postulaciones={postulaciones} />}
            </div>
            <Link href="/reclutador/postulaciones" className={ENLACE}>
              {t("Ver todas las postulaciones")}
              <Flecha />
            </Link>
          </TarjetaResumen>
          <div className="lg:col-span-3">
            <AnalisisDashboard
              postulaciones={postulaciones}
              onCambio={(nueva) =>
                setPostulaciones((actuales) =>
                  (actuales ?? []).map((p) => (p.id === nueva.id ? nueva : p)),
                )
              }
            />
          </div>
        </div>
      )}
    </>
  );
}
