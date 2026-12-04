"use client";

/**
 * Detalle de la citación del candidato seleccionado (RF-12). Muestra lo mismo que el
 * correo de la decisión: el mensaje, la dirección, la fecha, la hora y el teléfono.
 */

import { useEffect, useId, useRef } from "react";

import { IconoCheck } from "@/components/iconos";
import { Boton } from "@/components/ui";
import type { Citacion } from "@/lib/esquemas";
import type { Idioma } from "@/lib/idioma";
import { useIdioma, useTexto } from "@/lib/useTexto";

const DIAS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"];
const MESES = [
  "enero",
  "febrero",
  "marzo",
  "abril",
  "mayo",
  "junio",
  "julio",
  "agosto",
  "septiembre",
  "octubre",
  "noviembre",
  "diciembre",
];

/**
 * "jueves 10 de diciembre de 2026", igual que en el correo. La fecha es de calendario
 * (sin hora), así que se lee en UTC para que la zona del navegador no la cambie de día.
 */
export function fechaDeCitacion(fecha: string, idioma: Idioma): string {
  const dia = new Date(`${fecha}T00:00:00Z`);
  if (idioma === "en") {
    return new Intl.DateTimeFormat("en-US", { dateStyle: "full", timeZone: "UTC" }).format(dia);
  }
  return `${DIAS[dia.getUTCDay()]} ${dia.getUTCDate()} de ${MESES[dia.getUTCMonth()]} de ${dia.getUTCFullYear()}`;
}

/** "2:30 p. m." en español y "2:30 PM" en inglés, como en el correo. */
export function horaDeCitacion(hora: string, idioma: Idioma): string {
  const [h, m] = hora.split(":").map(Number);
  const doce = h % 12 || 12;
  const minutos = String(m).padStart(2, "0");
  if (idioma === "en") return `${doce}:${minutos} ${h < 12 ? "AM" : "PM"}`;
  return `${doce}:${minutos} ${h < 12 ? "a. m." : "p. m."}`;
}

export function DialogoCitacion({
  cargo,
  citacion,
  onCerrar,
}: {
  cargo: string;
  citacion: Citacion | null | undefined;
  onCerrar: () => void;
}) {
  const t = useTexto();
  const idioma = useIdioma();
  const id = useId();
  const dialogo = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const elemento = dialogo.current;
    if (elemento && !elemento.open) elemento.showModal();
    return () => elemento?.close();
  }, []);

  const datos = citacion && [
    { titulo: "Fecha", valor: fechaDeCitacion(citacion.fecha, idioma) },
    {
      titulo: "Hora",
      valor: t("{hora} (hora de Colombia)", { hora: horaDeCitacion(citacion.hora, idioma) }),
    },
    { titulo: "Lugar", valor: citacion.direccion },
    { titulo: "Teléfono de contacto", valor: citacion.telefono, telefono: true },
  ];

  return (
    <dialog
      ref={dialogo}
      aria-labelledby={`${id}-titulo`}
      onCancel={(e) => {
        // Escape: el cierre lo decide la lista que abrió el diálogo.
        e.preventDefault();
        onCerrar();
      }}
      className="m-auto w-[min(32rem,calc(100vw-2rem))] animate-aparecer-suave overflow-hidden rounded-2xl border border-slate-200 bg-superficie p-0 text-left text-base font-normal whitespace-normal text-tinta shadow-xl backdrop:bg-slate-950/50"
    >
      <div
        aria-hidden="true"
        className="h-1.5 bg-gradient-to-r from-marca-500 via-marca-700 to-emerald-500"
      />
      <div className="flex flex-col gap-4 p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <span className="mt-0.5 rounded-full bg-emerald-50 p-2 text-emerald-700 ring-1 ring-emerald-200">
            <IconoCheck className="h-5 w-5" />
          </span>
          <h2
            id={`${id}-titulo`}
            className="text-lg leading-snug font-semibold [overflow-wrap:anywhere]"
          >
            {t("¡Felicitaciones! Tu postulación fue seleccionada")}
          </h2>
        </div>
        {datos ? (
          <>
            <p className="leading-relaxed text-slate-600">
              {t(
                "El equipo de selección revisó tu postulación a {cargo} y decidió seleccionarte. Te esperamos en este encuentro:",
                { cargo },
              )}
            </p>
            <dl className="divide-y divide-slate-200 border-y border-slate-200">
              {datos.map(({ titulo, valor, telefono }) => (
                <div key={titulo} className="grid gap-1 py-2.5 sm:grid-cols-[9rem_1fr] sm:gap-3">
                  <dt className="text-sm text-slate-600">{t(titulo)}</dt>
                  <dd className="font-semibold [overflow-wrap:anywhere]">
                    {telefono ? (
                      <a
                        href={`tel:${valor.replace(/[^\d+]/g, "")}`}
                        className="text-enlace underline-offset-2 hover:underline"
                      >
                        {valor}
                      </a>
                    ) : (
                      valor
                    )}
                  </dd>
                </div>
              ))}
            </dl>
            <p className="rounded-xl border border-marca-200 bg-marca-50 px-4 py-3 text-sm leading-relaxed text-enlace-fuerte">
              {t("Si no puedes asistir o tienes preguntas, comunícate al teléfono indicado.")}
            </p>
          </>
        ) : (
          <p className="leading-relaxed text-slate-600">
            {t(
              "Los datos de la citación se enviaron a su correo. Esta selección es anterior a que se guardaran también aquí.",
            )}
          </p>
        )}
        <Boton type="button" onClick={onCerrar} className="self-end">
          {t("Cerrar")}
        </Boton>
      </div>
    </dialog>
  );
}
