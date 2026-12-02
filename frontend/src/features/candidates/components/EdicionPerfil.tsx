"use client";

/** Corrección de los datos extraídos de la hoja de vida (T22: RF-10). */

import { useState, type FormEvent } from "react";

import { AreaTexto, Aviso, Boton, Campo, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Perfil } from "@/lib/esquemas";

export function EdicionPerfil({
  perfil,
  onGuardado,
}: {
  perfil: Perfil;
  onGuardado: (perfil: Perfil) => void;
}) {
  const [error, setError] = useState<string | null>(null);
  const [guardado, setGuardado] = useState(false);
  const [enviando, setEnviando] = useState(false);

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = new FormData(evento.currentTarget);
    const texto = (campo: string) => String(datos.get(campo) ?? "").trim() || null;
    setEnviando(true);
    setError(null);
    setGuardado(false);
    try {
      const actualizado = await api<Perfil>("/candidato/perfil", {
        metodo: "PUT",
        cuerpo: {
          telefono: texto("telefono"),
          formacion: texto("formacion"),
          experiencia: texto("experiencia"),
          certificaciones: texto("certificaciones"),
          habilidades: String(datos.get("habilidades") ?? "")
            .split(",")
            .map((h) => h.trim())
            .filter(Boolean),
        },
      });
      onGuardado(actualizado);
      setGuardado(true);
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section
      aria-labelledby="titulo-datos"
      className="entrada rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]"
    >
      <h2 id="titulo-datos" className="text-lg font-semibold text-tinta">
        Mis datos profesionales
      </h2>
      <p className="mt-1 text-sm text-slate-600">
        Revise y corrija la información que extrajimos de su hoja de vida.
      </p>
      {perfil.requiere_revision && (
        <div className="mt-3">
          <Aviso tipo="info">
            Encontramos texto oculto o instrucciones en su hoja de vida. Lo excluimos del análisis y
            el reclutador revisará su perfil.
          </Aviso>
        </div>
      )}
      <form
        // La clave fuerza a recargar los valores cuando llega un perfil nuevo.
        key={perfil.fecha_carga_hoja_de_vida ?? "sin-hoja"}
        onSubmit={guardar}
        className="mt-4 flex flex-col gap-4"
      >
        {guardado && <Aviso tipo="exito">Guardamos sus cambios.</Aviso>}
        {error && <Aviso tipo="error">{error}</Aviso>}
        <Campo
          etiqueta="Teléfono"
          nombre="telefono"
          type="tel"
          maxLength={30}
          defaultValue={perfil.telefono ?? ""}
        />
        <AreaTexto etiqueta="Formación" nombre="formacion" defaultValue={perfil.formacion ?? ""} />
        <AreaTexto
          etiqueta="Experiencia"
          nombre="experiencia"
          rows={6}
          defaultValue={perfil.experiencia ?? ""}
        />
        <AreaTexto
          etiqueta="Certificaciones"
          nombre="certificaciones"
          defaultValue={perfil.certificaciones ?? ""}
        />
        <Campo
          etiqueta="Habilidades"
          nombre="habilidades"
          ayuda="Separadas por comas. Ejemplo: Python, SQL, Excel avanzado."
          defaultValue={perfil.habilidades.join(", ")}
        />
        <Boton type="submit" disabled={enviando} className="self-start">
          {enviando && <Spinner />}
          {enviando ? "Guardando…" : "Guardar cambios"}
        </Boton>
      </form>
    </section>
  );
}
