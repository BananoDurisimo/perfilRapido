"use client";

/**
 * Confirmación de la decisión del reclutador (RF-15). Al seleccionar pide los datos del
 * encuentro y al no seleccionar pide confirmar, porque en ambos casos el candidato recibe
 * un correo. Si el correo falla, la API no cambia el estado y se puede reintentar.
 */

import { useEffect, useId, useRef, useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaEncuentro, type EstadoPostulacion } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export type Decision = Extract<EstadoPostulacion, "seleccionada" | "no_seleccionada">;

export const AVISO_DECISION = "Estado actualizado. Enviamos el correo al candidato.";

export function esDecision(estado: EstadoPostulacion): estado is Decision {
  return estado === "seleccionada" || estado === "no_seleccionada";
}

/** Fecha de hoy en Colombia (AAAA-MM-DD), mínimo del campo de fecha. */
const hoyEnColombia = () =>
  new Date(Date.now() - 5 * 60 * 60 * 1000).toISOString().slice(0, "AAAA-MM-DD".length);

export function DialogoDecision({
  postulacionId,
  nombre,
  decision,
  onGuardado,
  onCerrar,
}: {
  postulacionId: number;
  nombre: string;
  decision: Decision;
  onGuardado: () => void;
  onCerrar: () => void;
}) {
  const t = useTexto();
  const id = useId();
  const dialogo = useRef<HTMLDialogElement>(null);
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const seleccion = decision === "seleccionada";

  useEffect(() => {
    const elemento = dialogo.current;
    if (elemento && !elemento.open) elemento.showModal();
    return () => elemento?.close();
  }, []);

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    let cuerpo: Record<string, unknown> = { estado: decision };
    if (seleccion) {
      const datos = Object.fromEntries(new FormData(evento.currentTarget));
      const validacion = esquemaEncuentro.safeParse(datos);
      if (!validacion.success) {
        setErrores(erroresPorCampo(validacion.error));
        return;
      }
      cuerpo = { ...cuerpo, encuentro: validacion.data };
    }
    setErrores({});
    setError(null);
    setEnviando(true);
    try {
      await api(`/reclutador/postulaciones/${postulacionId}/estado`, { metodo: "PUT", cuerpo });
      onGuardado();
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <dialog
      ref={dialogo}
      aria-labelledby={`${id}-titulo`}
      onCancel={(e) => {
        // Escape: el cierre lo decide el componente que abrió el diálogo.
        e.preventDefault();
        if (!enviando) onCerrar();
      }}
      className="m-auto w-[min(32rem,calc(100vw-2rem))] animate-aparecer-suave rounded-2xl border border-slate-200 bg-superficie p-5 text-left text-base font-normal whitespace-normal text-tinta shadow-xl backdrop:bg-slate-950/50 sm:p-6"
    >
      <form onSubmit={guardar} noValidate className="flex flex-col gap-4">
        <div>
          <h2 id={`${id}-titulo`} className="text-lg font-semibold [overflow-wrap:anywhere]">
            {t(seleccion ? "Seleccionar a {nombre}" : "No seleccionar a {nombre}", { nombre })}
          </h2>
          <p className="mt-1.5 text-sm leading-relaxed text-slate-600">
            {t(
              seleccion
                ? "Le enviaremos un correo con estos datos para el encuentro."
                : "Le enviaremos un correo para informarle que no continúa en el proceso.",
            )}
          </p>
        </div>
        {error && <Aviso tipo="error">{error}</Aviso>}
        {seleccion && (
          <>
            <Campo
              etiqueta={t("Dirección del encuentro")}
              nombre="direccion"
              id={`${id}-direccion`}
              maxLength={200}
              autoComplete="street-address"
              error={errores.direccion}
            />
            <div className="grid gap-4 sm:grid-cols-2">
              <Campo
                etiqueta={t("Fecha")}
                nombre="fecha"
                id={`${id}-fecha`}
                type="date"
                min={hoyEnColombia()}
                error={errores.fecha}
              />
              <Campo
                etiqueta={t("Hora")}
                nombre="hora"
                id={`${id}-hora`}
                type="time"
                error={errores.hora}
              />
            </div>
            <Campo
              etiqueta={t("Teléfono de contacto")}
              nombre="telefono"
              id={`${id}-telefono`}
              type="tel"
              maxLength={21}
              autoComplete="tel"
              error={errores.telefono}
            />
          </>
        )}
        <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <Boton type="button" variante="secundario" disabled={enviando} onClick={onCerrar}>
            <TextoFijo>Cancelar</TextoFijo>
          </Boton>
          <Boton type="submit" disabled={enviando}>
            {enviando && <Spinner />}
            <TextoFijo>{enviando ? "Enviando…" : "Guardar y enviar correo"}</TextoFijo>
          </Boton>
        </div>
      </form>
    </dialog>
  );
}
