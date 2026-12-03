"use client";

/**
 * Registro de candidatos (T20: RF-01).
 *
 * No pide atributos protegidos: solo nombre, correo, contraseña y la aceptación de la
 * política de tratamiento de datos, con enlace para leerla. Sin aceptarla no se envía.
 */

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner, Titulo, Volver } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaRegistro } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

type Respuesta = { mensaje: string; correo_enviado: boolean };

export function FormularioRegistro() {
  const t = useTexto();
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [resultado, setResultado] = useState<Respuesta | null>(null);
  const [enviando, setEnviando] = useState(false);
  // Al retroceder desde "Revise su correo" se conservan (nunca la contraseña).
  const [previos, setPrevios] = useState({ nombre: "", correo: "" });

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const formulario = new FormData(evento.currentTarget);
    const validacion = esquemaRegistro.safeParse({
      ...Object.fromEntries(formulario),
      acepta_politica: formulario.get("acepta_politica") === "on",
    });
    if (!validacion.success) {
      setErrores(erroresPorCampo(validacion.error));
      return;
    }
    setErrores({});
    setError(null);
    setEnviando(true);
    try {
      const { nombre, correo, contrasena, acepta_politica } = validacion.data;
      setPrevios({ nombre, correo });
      setResultado(
        await api<Respuesta>("/auth/registro", {
          metodo: "POST",
          cuerpo: { nombre, correo, contrasena, acepta_politica },
        }),
      );
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  if (resultado) {
    return (
      <>
        <Volver onClick={() => setResultado(null)} className="mb-3">
          {t("Volver al registro")}
        </Volver>
        <Titulo>{t("Revise su correo")}</Titulo>
        <Aviso tipo={resultado.correo_enviado ? "exito" : "info"}>{resultado.mensaje}</Aviso>
        <p className="mt-4 text-sm text-slate-700">
          {t("Debe verificar su correo antes de ingresar. ¿No le llegó?")}{" "}
          <Link href="/verificar-correo" className="text-enlace underline">
            {t("Solicitar un nuevo enlace")}
          </Link>
          .
        </p>
        <Link
          href="/login"
          className="mt-6 inline-flex min-h-11 w-full items-center justify-center rounded-xl bg-marca-700 px-4 text-sm font-semibold text-white transition-colors hover:bg-marca-800"
        >
          {t("Ir a iniciar sesión")}
        </Link>
      </>
    );
  }

  return (
    <>
      <Volver href="/" className="mb-3">
        {t("Volver al inicio")}
      </Volver>
      <Titulo>{t("Crear cuenta de candidato")}</Titulo>
      <form onSubmit={enviar} noValidate className="flex flex-col gap-4">
        {error && <Aviso tipo="error">{error}</Aviso>}
        <Campo
          etiqueta={t("Nombre completo")}
          nombre="nombre"
          autoComplete="name"
          defaultValue={previos.nombre}
          error={errores.nombre}
        />
        <Campo
          etiqueta={t("Correo electrónico")}
          nombre="correo"
          type="email"
          autoComplete="email"
          defaultValue={previos.correo}
          error={errores.correo}
        />
        <Campo
          etiqueta={t("Contraseña")}
          nombre="contrasena"
          type="password"
          autoComplete="new-password"
          ayuda={t("Mínimo 8 caracteres.")}
          error={errores.contrasena}
        />
        <Campo
          etiqueta={t("Confirmar contraseña")}
          nombre="confirmacion"
          type="password"
          autoComplete="new-password"
          error={errores.confirmacion}
        />
        <div className="flex flex-col gap-1">
          <div className="flex items-start gap-2">
            <input
              id="acepta_politica"
              name="acepta_politica"
              type="checkbox"
              className="mt-1"
              aria-invalid={errores.acepta_politica ? true : undefined}
              aria-describedby={errores.acepta_politica ? "acepta_politica-error" : undefined}
            />
            <label htmlFor="acepta_politica" className="text-sm text-slate-800">
              {t("Autorizo el tratamiento de mis datos personales según la")}{" "}
              <Link href="/politica-de-datos" target="_blank" className="text-enlace underline">
                {t("política de tratamiento de datos")}
              </Link>{" "}
              {t("(Ley 1581 de 2012).")}
            </label>
          </div>
          {errores.acepta_politica && (
            <p id="acepta_politica-error" className="text-sm text-red-700">
              {t(errores.acepta_politica)}
            </p>
          )}
        </div>
        <Boton type="submit" disabled={enviando} className="w-full py-2.5">
          {enviando && <Spinner />}
          <TextoFijo>{enviando ? "Creando cuenta…" : "Crear cuenta"}</TextoFijo>
        </Boton>
      </form>
      <p className="mt-4 text-sm">
        {t("¿Ya tiene cuenta?")}{" "}
        <Link href="/login" className="text-enlace underline">
          {t("Inicie sesión")}
        </Link>
      </p>
    </>
  );
}
