"use client";

/**
 * Eliminación de la cuenta del candidato (T22: RF-10, RF-16). Pide la contraseña y una
 * confirmación explícita, porque borra todos sus datos y no se puede deshacer.
 */

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner } from "@/components/ui";
import { api, cerrarSesion, mensajeDeError } from "@/lib/api";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";
import { useTexto } from "@/lib/useTexto";

export function EliminarCuenta() {
  const t = useTexto();
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useEstadoDeEnvio(false);

  async function eliminar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = new FormData(evento.currentTarget);
    if (datos.get("confirmo") !== "on") {
      setError("Marque la casilla para confirmar que desea eliminar su cuenta.");
      return;
    }
    setEnviando(true);
    setError(null);
    try {
      await api("/candidato/cuenta/eliminar", {
        metodo: "POST",
        cuerpo: { contrasena: String(datos.get("contrasena") ?? "") },
      });
      await cerrarSesion();
      router.replace("/");
      router.refresh();
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  }

  return (
    <section
      aria-labelledby="titulo-eliminar"
      className="entrada rounded-xl border border-red-200 bg-superficie p-4 sm:p-6 shadow-xs"
    >
      <h2 id="titulo-eliminar" className="text-lg font-semibold text-red-800">
        {t("Eliminar mi cuenta")}
      </h2>
      <p className="mt-1 text-sm text-slate-700">
        {t(
          "Se borran su perfil, sus postulaciones y sus análisis. Esta acción no se puede deshacer.",
        )}
      </p>
      <form onSubmit={eliminar} className="mt-4 flex flex-col gap-3">
        {error && <Aviso tipo="error">{error}</Aviso>}
        <Campo
          etiqueta={t("Contraseña actual")}
          nombre="contrasena"
          type="password"
          autoComplete="current-password"
          required
        />
        <div className="flex items-start gap-2">
          <input
            id="confirmo"
            name="confirmo"
            type="checkbox"
            className="mt-0.5 h-4 w-4 rounded border-slate-300 accent-red-600"
          />
          <label htmlFor="confirmo" className="text-sm text-slate-700">
            {t("Entiendo que se eliminarán todos mis datos.")}
          </label>
        </div>
        <Boton type="submit" variante="peligro" disabled={enviando} className="self-start">
          {enviando && <Spinner />}
          <TextoFijo>{enviando ? "Eliminando…" : "Eliminar mi cuenta"}</TextoFijo>
        </Boton>
      </form>
    </section>
  );
}
