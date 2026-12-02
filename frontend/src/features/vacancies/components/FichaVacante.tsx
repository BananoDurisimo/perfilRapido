/** Información completa de una vacante publicada con el botón de postulación (RF-07, RF-11). */

import type { ReactNode } from "react";

import { BotonPostulacion } from "@/features/job-applications/components/BotonPostulacion";
import { ResumenOferta } from "@/features/vacancies/components/ResumenOferta";
import type { Vacante } from "@/lib/esquemas";

const formatoFecha = new Intl.DateTimeFormat("es-CO", { dateStyle: "long" });

function Seccion({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <section>
      <h3 className="mb-2 text-base font-semibold text-tinta">{titulo}</h3>
      {children}
    </section>
  );
}

const TEXTO = "leading-relaxed whitespace-pre-line [overflow-wrap:anywhere] text-slate-700";

export function FichaVacante({ vacante }: { vacante: Vacante }) {
  return (
    <article className="entrada overflow-hidden rounded-2xl border border-slate-200/80 bg-superficie shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
      <header className="flex flex-col gap-4 border-b border-slate-200/70 bg-gradient-to-r from-marca-50/70 to-superficie px-4 py-5 sm:px-6">
        <div>
          <h2 className="text-xl font-semibold [overflow-wrap:anywhere] text-tinta sm:text-2xl">
            {vacante.cargo}
          </h2>
          <p className="mt-1 text-xs text-slate-500">
            Publicada el {formatoFecha.format(new Date(vacante.fecha_creacion))}
          </p>
        </div>
        {/* La clave reinicia el estado de la postulación al cambiar de vacante. */}
        <BotonPostulacion key={vacante.id} vacanteId={vacante.id} />
      </header>
      <div className="flex flex-col gap-6 px-4 py-5 sm:p-6">
        <Seccion titulo="Resumen">
          <ResumenOferta oferta={vacante} />
        </Seccion>
        <Seccion titulo="Descripción">
          <p className={TEXTO}>{vacante.descripcion}</p>
        </Seccion>
        <Seccion titulo="Habilidades necesarias">
          {vacante.requisitos.length > 0 ? (
            <ul className="flex flex-wrap gap-2">
              {vacante.requisitos.map((r) => (
                <li
                  key={r.habilidad}
                  className="rounded-lg bg-marca-50 px-2.5 py-1 text-sm font-medium text-enlace-fuerte"
                >
                  {r.habilidad}
                  {r.nivel && <span className="font-normal text-enlace"> ({r.nivel})</span>}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-slate-500">No especificadas</p>
          )}
        </Seccion>
        <div className="grid gap-6 sm:grid-cols-2">
          <Seccion titulo="Formación requerida">
            <p className={TEXTO}>{vacante.formacion_requerida ?? "No especificada"}</p>
          </Seccion>
          <Seccion titulo="Experiencia requerida">
            <p className={TEXTO}>{vacante.experiencia_requerida ?? "No especificada"}</p>
          </Seccion>
        </div>
      </div>
    </article>
  );
}
