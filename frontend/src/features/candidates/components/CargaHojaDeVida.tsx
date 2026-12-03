"use client";

/** Carga de la hoja de vida (T22: RF-08). Valida formato y tamaño antes de enviar. */

import { useRef, useState, type ChangeEvent } from "react";

import { IconoSubir } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Perfil } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export const TAMANO_MAXIMO = 5 * 1024 * 1024;
const EXTENSIONES = [".pdf", ".docx"];

export function validarArchivo(archivo: File): string | null {
  const nombre = archivo.name.toLowerCase();
  if (!EXTENSIONES.some((extension) => nombre.endsWith(extension))) {
    return "Solo se admiten hojas de vida en PDF o DOCX.";
  }
  if (archivo.size > TAMANO_MAXIMO) {
    return "La hoja de vida no puede superar 5 MB.";
  }
  if (archivo.size === 0) {
    return "El archivo está vacío.";
  }
  return null;
}

export function CargaHojaDeVida({ onCargada }: { onCargada: (perfil: Perfil) => void }) {
  const t = useTexto();
  const entrada = useRef<HTMLInputElement>(null);
  const [archivo, setArchivo] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [exito, setExito] = useState(false);
  const [enviando, setEnviando] = useState(false);

  function elegir(evento: ChangeEvent<HTMLInputElement>) {
    const elegido = evento.target.files?.[0] ?? null;
    setExito(false);
    setArchivo(elegido);
    setError(elegido ? validarArchivo(elegido) : null);
  }

  async function cargar() {
    if (!archivo || validarArchivo(archivo)) return;
    setEnviando(true);
    setError(null);
    try {
      const perfil = await api<Perfil>("/candidato/hoja-de-vida", { metodo: "PUT", archivo });
      onCargada(perfil);
      setExito(true);
      setArchivo(null);
      if (entrada.current) entrada.current.value = "";
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section
      aria-labelledby="titulo-hoja"
      className="entrada rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]"
    >
      <h2 id="titulo-hoja" className="text-lg font-semibold text-tinta">
        {t("Hoja de vida")}
      </h2>
      <p id="ayuda-hoja" className="mt-1 text-sm text-slate-600">
        {t(
          "PDF o DOCX de máximo 5 MB. Extraemos su información profesional y eliminamos el archivo; no guardamos datos como edad, estado civil, religión o dirección.",
        )}
      </p>
      <div className="mt-4 flex flex-col gap-3">
        {exito && (
          <Aviso tipo="exito">{t("Procesamos su hoja de vida. Revise sus datos abajo.")}</Aviso>
        )}
        {error && <Aviso tipo="error">{error}</Aviso>}
        <div className="flex flex-col items-center gap-3 rounded-xl border-2 border-dashed border-slate-300 bg-slate-50/60 px-4 py-6 text-center transition-colors hover:border-marca-300 hover:bg-marca-50/40">
          <span className="rounded-full bg-superficie p-3 text-enlace shadow-xs ring-1 ring-slate-200">
            <IconoSubir />
          </span>
          <label htmlFor="archivo" className="text-sm font-medium text-slate-700">
            {t("Seleccionar archivo")}
          </label>
          <input
            ref={entrada}
            id="archivo"
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            aria-describedby="ayuda-hoja"
            onChange={elegir}
            className="max-w-full text-sm text-slate-600 file:mr-3 file:cursor-pointer file:rounded-lg file:border-0 file:bg-marca-600 file:px-3 file:py-1.5 file:text-sm file:font-medium file:text-white file:transition-colors hover:file:bg-marca-700"
          />
        </div>
        <Boton
          onClick={cargar}
          disabled={!archivo || Boolean(error) || enviando}
          className="self-start"
        >
          {enviando && <Spinner />}
          <TextoFijo>{enviando ? "Procesando hoja de vida…" : "Cargar hoja de vida"}</TextoFijo>
        </Boton>
      </div>
    </section>
  );
}
