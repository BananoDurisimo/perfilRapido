"use client";

/**
 * Formulario de un solo correo, usado para reenviar el enlace de verificación (RF-02) y
 * para pedir la recuperación de contraseña (RF-04). La API responde igual exista o no
 * la cuenta, y la pantalla también.
 */

import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaCorreo } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

type Props = { ruta: string; textoBoton: string };

export function FormularioCorreo({ ruta, textoBoton }: Props) {
  const t = useTexto();
  const [errorCampo, setErrorCampo] = useState<string | undefined>();
  const [error, setError] = useState<string | null>(null);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const validacion = esquemaCorreo.safeParse(
      Object.fromEntries(new FormData(evento.currentTarget)),
    );
    if (!validacion.success) {
      setErrorCampo(erroresPorCampo(validacion.error).correo);
      return;
    }
    setErrorCampo(undefined);
    setError(null);
    setEnviando(true);
    try {
      const respuesta = await api<{ mensaje: string }>(ruta, {
        metodo: "POST",
        cuerpo: validacion.data,
      });
      setMensaje(respuesta.mensaje);
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={enviar} noValidate className="flex flex-col gap-4">
      {mensaje && <Aviso tipo="exito">{mensaje}</Aviso>}
      {error && <Aviso tipo="error">{error}</Aviso>}
      <Campo
        etiqueta={t("Correo electrónico")}
        nombre="correo"
        type="email"
        autoComplete="email"
        error={errorCampo}
      />
      <Boton type="submit" disabled={enviando} className="w-full py-2.5">
        {enviando && <Spinner />}
        <TextoFijo>{enviando ? "Enviando…" : textoBoton}</TextoFijo>
      </Boton>
    </form>
  );
}
