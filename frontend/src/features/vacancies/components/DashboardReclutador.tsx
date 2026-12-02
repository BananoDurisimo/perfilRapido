"use client";

/** Dashboard del reclutador: resumen de vacantes, postulaciones y análisis (T23). */

import Link from "next/link";
import { useEffect, useState, type ReactNode } from "react";

import { IconoFlecha, IconoGrafico, IconoMaletin, IconoUsuarios } from "@/components/iconos";
import { Aviso, Esqueleto, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_POSTULACION, type EstadoPostulacion } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export type Resumen = {
  vacantes_por_estado: Record<string, number>;
  postulaciones_por_estado: Record<string, number>;
  analisis_por_nivel: Record<string, number>;
  analisis_pendientes: number;
  analisis_con_error: number;
  perfiles_en_revision: number;
};

const sumar = (conteos: Record<string, number>) =>
  Object.values(conteos).reduce((a, b) => a + b, 0);

function TarjetaResumen({
  titulo,
  icono,
  retraso,
  children,
}: {
  titulo: string;
  icono: ReactNode;
  retraso: number;
  children: ReactNode;
}) {
  return (
    <section
      className="entrada flex flex-col rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)] transition-shadow duration-200 hover:shadow-md"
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
  return <p className="mb-3 text-4xl font-semibold tracking-tight text-tinta">{valor}</p>;
}

function Fila({ etiqueta, valor }: { etiqueta: string; valor: number }) {
  return (
    <div className="flex justify-between border-b border-slate-100 py-1.5 last:border-0">
      <dt className="text-slate-600">{etiqueta}</dt>
      <dd className="font-semibold text-tinta tabular-nums">{valor}</dd>
    </div>
  );
}

/** Barra apilada decorativa con la proporción de niveles; los números están en la lista. */
function BarraNiveles({ alto, medio, bajo }: { alto: number; medio: number; bajo: number }) {
  const total = alto + medio + bajo;
  if (total === 0) return null;
  const tramos = [
    { valor: alto, clase: "bg-emerald-500" },
    { valor: medio, clase: "bg-amber-400" },
    { valor: bajo, clase: "bg-slate-300" },
  ];
  return (
    <div aria-hidden="true" className="mb-3 flex h-2 overflow-hidden rounded-full bg-slate-100">
      {tramos.map(({ valor, clase }) => (
        <div
          key={clase}
          className={`${clase} transition-[width] duration-700`}
          style={{ width: `${(valor / total) * 100}%` }}
        />
      ))}
    </div>
  );
}

const ENLACE =
  "group mt-auto inline-flex items-center gap-1 self-start pt-4 text-sm font-medium text-enlace";

export function DashboardReclutador() {
  const t = useTexto();
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Resumen>("/reclutador/resumen")
      .then(setResumen)
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  return (
    <>
      <Titulo descripcion={t("Estado general de sus vacantes, postulaciones y análisis.")}>
        {t("Resumen")}
      </Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resumen && <Esqueleto filas={3} />}
      {resumen && (
        <div className="grid gap-4 md:grid-cols-3">
          <TarjetaResumen titulo={t("Vacantes")} icono={<IconoMaletin />} retraso={0}>
            <Total valor={sumar(resumen.vacantes_por_estado)} />
            <dl className="text-sm">
              <Fila etiqueta={t("Publicadas")} valor={resumen.vacantes_por_estado.publicada ?? 0} />
              <Fila etiqueta={t("Borradores")} valor={resumen.vacantes_por_estado.borrador ?? 0} />
              <Fila etiqueta={t("Cerradas")} valor={resumen.vacantes_por_estado.cerrada ?? 0} />
            </dl>
            <Link href="/reclutador/vacantes" className={ENLACE}>
              {t("Gestionar vacantes")}
              <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
          </TarjetaResumen>
          <TarjetaResumen titulo={t("Postulaciones")} icono={<IconoUsuarios />} retraso={70}>
            <Total valor={sumar(resumen.postulaciones_por_estado)} />
            <dl className="text-sm">
              {(Object.keys(ETIQUETAS_ESTADO_POSTULACION) as EstadoPostulacion[]).map((estado) => (
                <Fila
                  key={estado}
                  etiqueta={t(ETIQUETAS_ESTADO_POSTULACION[estado])}
                  valor={resumen.postulaciones_por_estado[estado] ?? 0}
                />
              ))}
            </dl>
          </TarjetaResumen>
          <TarjetaResumen titulo={t("Análisis")} icono={<IconoGrafico />} retraso={140}>
            <BarraNiveles
              alto={resumen.analisis_por_nivel.alto ?? 0}
              medio={resumen.analisis_por_nivel.medio ?? 0}
              bajo={resumen.analisis_por_nivel.bajo ?? 0}
            />
            <dl className="text-sm">
              <Fila
                etiqueta={t("Coincidencia alta")}
                valor={resumen.analisis_por_nivel.alto ?? 0}
              />
              <Fila
                etiqueta={t("Coincidencia media")}
                valor={resumen.analisis_por_nivel.medio ?? 0}
              />
              <Fila
                etiqueta={t("Coincidencia baja")}
                valor={resumen.analisis_por_nivel.bajo ?? 0}
              />
              <Fila etiqueta={t("Pendientes")} valor={resumen.analisis_pendientes} />
              <Fila etiqueta={t("Con error (reintentables)")} valor={resumen.analisis_con_error} />
              <Fila etiqueta={t("Perfiles para revisar")} valor={resumen.perfiles_en_revision} />
            </dl>
            <p className="mt-auto pt-4 text-xs text-slate-500">
              {t("El análisis es un apoyo: la decisión sobre cada postulación es suya.")}
            </p>
          </TarjetaResumen>
        </div>
      )}
    </>
  );
}
