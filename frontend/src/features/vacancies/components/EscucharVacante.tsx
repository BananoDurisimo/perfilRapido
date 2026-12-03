"use client";

/**
 * Escuchar toda la vacante (RF-07). Lee solo la vacante recibida, con la voz del
 * dispositivo. Al pausar, terminar o fallar se anuncia el estado; mientras lee no, para no
 * hablar a la vez que el lector de pantalla.
 */

import { useEffect, useRef, useState, useSyncExternalStore } from "react";

import { IconoAudio, IconoDetener, IconoPausa, IconoReiniciar } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton } from "@/components/ui";
import type { Vacante } from "@/lib/esquemas";
import {
  admiteLectura,
  fragmentosDeVacante,
  idiomaDeLectura,
  Lector,
  type EstadoLectura,
} from "@/lib/lectura";
import type { Idioma } from "@/lib/idioma";
import { useTexto } from "@/lib/useTexto";

const sinCambios = () => () => {};

const PRINCIPAL = {
  detenida: "Escuchar toda la vacante",
  leyendo: "Pausar lectura",
  pausada: "Continuar lectura",
  terminada: "Volver a escuchar",
  error: "Escuchar toda la vacante",
  "sin-voz": "Escuchar toda la vacante",
} as const;

export function EscucharVacante({ vacante, idioma }: { vacante: Vacante; idioma: Idioma }) {
  const t = useTexto();
  // El servidor no sabe si el navegador lo admite: se asume que sí hasta hidratar.
  const admite = useSyncExternalStore(sinCambios, admiteLectura, () => true);
  const [estado, setEstado] = useState<EstadoLectura>("detenida");
  const lector = useRef<Lector | null>(null);
  const principal = useRef<HTMLButtonElement>(null);
  const controles = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!admiteLectura()) return;
    // Adelanta la carga de las voces, que en algunos navegadores es diferida.
    window.speechSynthesis.getVoices();
    const callar = () => lector.current?.cerrar();
    window.addEventListener("pagehide", callar);
    return () => {
      window.removeEventListener("pagehide", callar);
      callar();
      setEstado("detenida");
    };
  }, []);

  if (!admite) {
    return <Aviso tipo="info">{t("Su navegador no admite la lectura en voz alta.")}</Aviso>;
  }

  function cambiar(nuevo: EstadoLectura) {
    // Si desaparece el botón que tenía el foco, el foco pasa al principal.
    const enControles = controles.current?.contains(document.activeElement);
    if (enControles && nuevo !== "leyendo" && nuevo !== "pausada") principal.current?.focus();
    setEstado(nuevo);
  }

  function empezar() {
    lector.current?.cerrar();
    lector.current = new Lector(
      fragmentosDeVacante(vacante, idioma),
      idiomaDeLectura(vacante, idioma),
      cambiar,
    );
    lector.current.desdeElInicio();
  }

  function alPulsar() {
    if (estado === "leyendo") lector.current?.pausar();
    else if (estado === "pausada") lector.current?.continuar();
    else empezar();
  }

  const enCurso = estado === "leyendo" || estado === "pausada";
  const Icono = estado === "leyendo" ? IconoPausa : IconoAudio;
  const aviso = {
    detenida: null,
    leyendo: null,
    pausada: "Lectura en pausa.",
    terminada: "Terminó la lectura. Puede postularse con el botón «Postularme».",
    error: null,
    "sin-voz": null,
  }[estado];

  return (
    <div role="group" aria-label={t("Lectura en voz alta")} className="flex flex-col gap-2">
      <div className="flex flex-wrap gap-2">
        <Boton
          ref={principal}
          type="button"
          variante="secundario"
          onClick={alPulsar}
          className="w-full sm:w-auto"
        >
          <Icono className="h-5 w-5 shrink-0" />
          <TextoFijo>{PRINCIPAL[estado]}</TextoFijo>
        </Boton>
        {enCurso && (
          <div ref={controles} className="flex w-full flex-wrap gap-2 sm:w-auto">
            <Boton
              type="button"
              variante="fantasma"
              onClick={() => lector.current?.desdeElInicio()}
              className="flex-1 sm:flex-none"
            >
              <IconoReiniciar className="h-4 w-4 shrink-0" />
              <TextoFijo>Desde el inicio</TextoFijo>
            </Boton>
            <Boton
              type="button"
              variante="fantasma"
              onClick={() => lector.current?.detener()}
              className="flex-1 sm:flex-none"
            >
              <IconoDetener className="h-4 w-4 shrink-0" />
              <TextoFijo>Detener lectura</TextoFijo>
            </Boton>
          </div>
        )}
      </div>
      <p aria-live="polite" className="text-xs text-slate-600 empty:hidden">
        {aviso && t(aviso)}
      </p>
      {estado === "sin-voz" && (
        <Aviso tipo="error">
          {idiomaDeLectura(vacante, idioma) === "es"
            ? "Su dispositivo no tiene una voz en español instalada. Agréguela en la configuración o pruebe con otro navegador."
            : "Su dispositivo no tiene una voz en inglés instalada. Agréguela en la configuración o pruebe con otro navegador."}
        </Aviso>
      )}
      {estado === "error" && (
        <Aviso tipo="error">{t("No se pudo reproducir la lectura. Intente de nuevo.")}</Aviso>
      )}
    </div>
  );
}
