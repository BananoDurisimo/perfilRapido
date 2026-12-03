"use client";

/**
 * Inicio de sesión (T20: RF-03). Un candidato que aún no carga su hoja de vida llega primero
 * a su perfil, para cargarla.
 */

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, Spinner, Titulo, Volver } from "@/components/ui";
import { AccesoRapido } from "@/features/auth/components/AccesoRapido";
import { ACCESO_DEMO_ACTIVO } from "@/features/auth/cuentasDemo";
import { api, ErrorApi, iniciarSesion, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaLogin, type Perfil } from "@/lib/esquemas";
import { esRol, INICIO_POR_ROL, rolDeRuta, rutaInternaSegura } from "@/lib/rutas";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";
import { useTexto } from "@/lib/useTexto";

/** Si no se puede saber, se asume que sí: no se desvía a nadie por un fallo. */
async function faltaHojaDeVida(): Promise<boolean> {
  try {
    return !(await api<Perfil>("/candidato/perfil")).tiene_hoja_de_vida;
  } catch {
    return false;
  }
}

export function FormularioLogin() {
  const t = useTexto();
  const router = useRouter();
  const parametros = useSearchParams();
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<{ codigo: string; mensaje: string } | null>(null);
  const [enviando, setEnviando] = useEstadoDeEnvio(false);
  // Correo de la cuenta de demostración que está ingresando, si la hay.
  const [ingresandoDemo, setIngresandoDemo] = useEstadoDeEnvio<string | null>(null);

  async function enviar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = Object.fromEntries(new FormData(evento.currentTarget));
    const validacion = esquemaLogin.safeParse(datos);
    if (!validacion.success) {
      setErrores(erroresPorCampo(validacion.error));
      return;
    }
    setErrores({});
    setEnviando(true);
    await ingresar(validacion.data.correo, validacion.data.contrasena);
  }

  async function ingresarDemo(correo: string, contrasena: string) {
    setErrores({});
    setIngresandoDemo(correo);
    await ingresar(correo, contrasena);
  }

  async function ingresar(correo: string, contrasena: string) {
    setError(null);
    try {
      const { rol } = await iniciarSesion(correo, contrasena);
      const siguiente = rutaInternaSegura(parametros.get("siguiente"));
      const destino =
        siguiente && esRol(rol) && rolDeRuta(siguiente.split("?")[0]) === rol
          ? siguiente
          : esRol(rol)
            ? INICIO_POR_ROL[rol]
            : "/";
      const primerPaso = rol === "candidato" && (await faltaHojaDeVida());
      router.replace(primerPaso ? "/perfil" : destino);
      router.refresh();
    } catch (e) {
      setError({ codigo: e instanceof ErrorApi ? e.codigo : "ERROR", mensaje: mensajeDeError(e) });
      setEnviando(false);
      setIngresandoDemo(null);
    }
  }

  return (
    <>
      <Volver href="/" className="mb-3">
        {t("Volver al inicio")}
      </Volver>
      <Titulo>{t("Iniciar sesión")}</Titulo>
      <form onSubmit={enviar} noValidate className="flex flex-col gap-4">
        {error && (
          <Aviso tipo="error">
            {t(error.mensaje)}{" "}
            {error.codigo === "CORREO_NO_VERIFICADO" && (
              <Link href="/verificar-correo" className="underline">
                {t("Reenviar el enlace de verificación")}
              </Link>
            )}
          </Aviso>
        )}
        <Campo
          etiqueta={t("Correo electrónico")}
          nombre="correo"
          type="email"
          autoComplete="email"
          error={errores.correo}
        />
        <Campo
          etiqueta={t("Contraseña")}
          nombre="contrasena"
          type="password"
          autoComplete="current-password"
          error={errores.contrasena}
        />
        <Boton
          type="submit"
          disabled={enviando || ingresandoDemo !== null}
          className="w-full py-2.5"
        >
          {enviando && <Spinner />}
          <TextoFijo>{enviando ? "Ingresando…" : "Ingresar"}</TextoFijo>
        </Boton>
      </form>
      <div className="mt-4 flex flex-col gap-2 text-sm">
        <Link href="/recuperar" className="text-enlace underline">
          {t("¿Olvidó su contraseña?")}
        </Link>
        <p>
          {t("¿Busca empleo?")}{" "}
          <Link href="/registro" className="text-enlace underline">
            {t("Cree su cuenta de candidato")}
          </Link>
        </p>
      </div>
      {ACCESO_DEMO_ACTIVO && <AccesoRapido ingresando={ingresandoDemo} onIngresar={ingresarDemo} />}
    </>
  );
}
