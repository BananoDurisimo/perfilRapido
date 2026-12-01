/**
 * Sesión en cookies seguras (T19, Constitución 2 y 6).
 *
 * Los tokens solo viven en cookies `httpOnly`, `Secure` y `SameSite=Strict`: el
 * JavaScript del navegador nunca los lee. Solo los route handlers de Next.js los usan
 * para llamar a la API. La cookie del rol también es `httpOnly`: sirve al proxy para
 * orientar la navegación.
 *
 * Solo para uso en el servidor (route handlers y proxy).
 */

import type { NextResponse } from "next/server";

export const COOKIE_ACCESO = "pr_acceso";
export const COOKIE_RENOVACION = "pr_renovacion";
export const COOKIE_ROL = "pr_rol";

const SIETE_DIAS = 7 * 24 * 60 * 60;

const opcionesBase = {
  httpOnly: true,
  secure: true,
  sameSite: "strict" as const,
  path: "/",
};

export type DatosSesion = {
  token_acceso: string;
  token_renovacion: string;
  expira_en: number;
  rol: string;
};

export function guardarSesion(respuesta: NextResponse, datos: DatosSesion): void {
  respuesta.cookies.set(COOKIE_ACCESO, datos.token_acceso, {
    ...opcionesBase,
    maxAge: datos.expira_en,
  });
  respuesta.cookies.set(COOKIE_RENOVACION, datos.token_renovacion, {
    ...opcionesBase,
    maxAge: SIETE_DIAS,
  });
  respuesta.cookies.set(COOKIE_ROL, datos.rol, { ...opcionesBase, maxAge: SIETE_DIAS });
}

export function borrarSesion(respuesta: NextResponse): void {
  for (const nombre of [COOKIE_ACCESO, COOKIE_RENOVACION, COOKIE_ROL]) {
    respuesta.cookies.set(nombre, "", { ...opcionesBase, maxAge: 0 });
  }
}
