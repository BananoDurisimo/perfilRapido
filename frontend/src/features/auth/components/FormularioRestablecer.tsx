"use client";

/** Restablecimiento de contraseña con el enlace recibido por correo (T20: RF-04). */

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaRestablecer } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export function FormularioRestablecer() {
  const t = useTexto();
  const token = useSearchParams().get("token");
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [listo, setListo] = useState(false);
  const [enviando, setEnviando] = useState(false);

  if (!token) {
    return (
      <>
        <Titulo>{t("Restablecer contraseña")}</Titulo>
        <Aviso tipo="error">{t("El enlace no es válido.")}</Aviso>
        <Link href="/recuperar" className="mt-4 inline-block text-enlace underline">
          {t("Solicitar un nuevo enlace")}
        </Link>
      </>
    );
  }

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const validacion = esquemaRestablecer.safeParse(
      Object.fromEntries(new FormData(evento.currentTarget)),
    );
    if (!validacion.success) {
      setErrores(erroresPorCampo(validacion.error));
      return;
    }
    setErrores({});
    setError(null);
    setEnviando(true);
    try {
      await api("/auth/restablecer-contrasena", {
        metodo: "POST",
        cuerpo: { token, nueva_contrasena: validacion.data.nueva_contrasena },
      });
      setListo(true);
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  if (listo) {
    return (
      <>
        <Titulo>{t("Contraseña actualizada")}</Titulo>
        <Aviso tipo="exito">{t("Ya puede iniciar sesión con su nueva contraseña.")}</Aviso>
        <Link href="/login" className="mt-4 inline-block text-enlace underline">
          {t("Iniciar sesión")}
        </Link>
      </>
    );
  }

  return (
    <>
      <Titulo>{t("Nueva contraseña")}</Titulo>
      <form onSubmit={enviar} noValidate className="flex flex-col gap-4">
        {error && (
          <Aviso tipo="error">
            {t(error)}{" "}
            <Link href="/recuperar" className="underline">
              {t("Solicitar un nuevo enlace")}
            </Link>
          </Aviso>
        )}
        <Campo
          etiqueta={t("Nueva contraseña")}
          nombre="nueva_contrasena"
          type="password"
          autoComplete="new-password"
          ayuda={t("Mínimo 8 caracteres.")}
          error={errores.nueva_contrasena}
        />
        <Campo
          etiqueta={t("Confirmar contraseña")}
          nombre="confirmacion"
          type="password"
          autoComplete="new-password"
          error={errores.confirmacion}
        />
        <Boton type="submit" disabled={enviando} className="w-full py-2.5">
          {enviando && <Spinner />}
          <TextoFijo>{enviando ? "Guardando…" : "Guardar contraseña"}</TextoFijo>
        </Boton>
      </form>
    </>
  );
}
