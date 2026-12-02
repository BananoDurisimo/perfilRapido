"use client";

/**
 * Verificación del correo (T20: RF-02). Con `?token=` activa la cuenta; si el enlace no
 * sirve (o no hay token) ofrece reenviarlo.
 */

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Aviso, Cargando, Titulo, Volver } from "@/components/ui";
import { FormularioCorreo } from "@/features/auth/components/FormularioCorreo";
import { api, mensajeDeError } from "@/lib/api";

type Estado = { tipo: "verificando" } | { tipo: "verificado" } | { tipo: "error"; mensaje: string };

export function VerificacionCorreo() {
  const token = useSearchParams().get("token");
  const [estado, setEstado] = useState<Estado | null>(token ? { tipo: "verificando" } : null);

  useEffect(() => {
    if (!token) return;
    let vigente = true;
    api("/auth/verificar-correo", { metodo: "POST", cuerpo: { token } })
      .then(() => vigente && setEstado({ tipo: "verificado" }))
      .catch((e) => vigente && setEstado({ tipo: "error", mensaje: mensajeDeError(e) }));
    return () => {
      vigente = false;
    };
  }, [token]);

  if (estado?.tipo === "verificando") {
    return <Cargando texto="Verificando su correo…" />;
  }
  if (estado?.tipo === "verificado") {
    return (
      <>
        <Titulo>Correo verificado</Titulo>
        <Aviso tipo="exito">Su cuenta está activa.</Aviso>
        <Link href="/login" className="mt-4 inline-block text-enlace underline">
          Iniciar sesión
        </Link>
      </>
    );
  }
  return (
    <>
      <Volver href="/login" className="mb-3">
        Volver al inicio de sesión
      </Volver>
      <Titulo>Verificar correo</Titulo>
      {estado?.tipo === "error" && (
        <div className="mb-4">
          <Aviso tipo="error">{estado.mensaje}</Aviso>
        </div>
      )}
      <p className="mb-4 text-sm text-slate-700">
        Escriba su correo y le enviaremos un nuevo enlace de verificación.
      </p>
      <FormularioCorreo ruta="/auth/reenviar-verificacion" textoBoton="Reenviar enlace" />
    </>
  );
}
