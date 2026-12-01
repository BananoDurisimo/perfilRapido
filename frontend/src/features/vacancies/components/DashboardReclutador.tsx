"use client";

/** Dashboard del reclutador: resumen de vacantes, postulaciones y análisis (T23). */

import Link from "next/link";
import { useEffect, useState } from "react";

import { Aviso, Cargando, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_POSTULACION, type EstadoPostulacion } from "@/lib/esquemas";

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

function Tarjeta({ titulo, children }: { titulo: string; children: React.ReactNode }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5">
      <h2 className="mb-3 text-sm font-medium uppercase tracking-wide text-slate-500">{titulo}</h2>
      {children}
    </section>
  );
}

function Fila({ etiqueta, valor }: { etiqueta: string; valor: number }) {
  return (
    <div className="flex justify-between border-b border-slate-100 py-1 last:border-0">
      <dt>{etiqueta}</dt>
      <dd className="font-semibold">{valor}</dd>
    </div>
  );
}

export function DashboardReclutador() {
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Resumen>("/reclutador/resumen")
      .then(setResumen)
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  return (
    <>
      <Titulo>Resumen</Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resumen && <Cargando />}
      {resumen && (
        <div className="grid gap-4 md:grid-cols-3">
          <Tarjeta titulo="Vacantes">
            <p className="mb-2 text-3xl font-semibold">{sumar(resumen.vacantes_por_estado)}</p>
            <dl className="text-sm">
              <Fila etiqueta="Publicadas" valor={resumen.vacantes_por_estado.publicada ?? 0} />
              <Fila etiqueta="Borradores" valor={resumen.vacantes_por_estado.borrador ?? 0} />
              <Fila etiqueta="Cerradas" valor={resumen.vacantes_por_estado.cerrada ?? 0} />
            </dl>
            <Link
              href="/reclutador/vacantes"
              className="mt-3 inline-block text-sm text-indigo-700 underline"
            >
              Gestionar vacantes
            </Link>
          </Tarjeta>
          <Tarjeta titulo="Postulaciones">
            <p className="mb-2 text-3xl font-semibold">{sumar(resumen.postulaciones_por_estado)}</p>
            <dl className="text-sm">
              {(Object.keys(ETIQUETAS_ESTADO_POSTULACION) as EstadoPostulacion[]).map((estado) => (
                <Fila
                  key={estado}
                  etiqueta={ETIQUETAS_ESTADO_POSTULACION[estado]}
                  valor={resumen.postulaciones_por_estado[estado] ?? 0}
                />
              ))}
            </dl>
          </Tarjeta>
          <Tarjeta titulo="Análisis">
            <dl className="text-sm">
              <Fila etiqueta="Coincidencia alta" valor={resumen.analisis_por_nivel.alto ?? 0} />
              <Fila etiqueta="Coincidencia media" valor={resumen.analisis_por_nivel.medio ?? 0} />
              <Fila etiqueta="Coincidencia baja" valor={resumen.analisis_por_nivel.bajo ?? 0} />
              <Fila etiqueta="Pendientes" valor={resumen.analisis_pendientes} />
              <Fila etiqueta="Con error (reintentables)" valor={resumen.analisis_con_error} />
              <Fila etiqueta="Perfiles para revisar" valor={resumen.perfiles_en_revision} />
            </dl>
            <p className="mt-3 text-xs text-slate-500">
              El análisis es un apoyo: la decisión sobre cada postulación es suya.
            </p>
          </Tarjeta>
        </div>
      )}
    </>
  );
}
