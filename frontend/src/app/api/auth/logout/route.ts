/** Cierre de sesión (T19): revoca el token de renovación en la API y borra las cookies. */

import { NextResponse, type NextRequest } from "next/server";

import { llamarApi } from "@/lib/api-servidor";
import { mismoOrigen } from "@/lib/csrf";
import { borrarSesion, COOKIE_RENOVACION } from "@/lib/sesion";

export async function POST(request: NextRequest) {
  const rechazo = mismoOrigen(request);
  if (rechazo) return rechazo;

  const renovacion = request.cookies.get(COOKIE_RENOVACION)?.value;
  if (renovacion) {
    await llamarApi("/auth/cerrar-sesion", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token_renovacion: renovacion }),
    });
  }
  const salida = new NextResponse(null, { status: 204 });
  borrarSesion(salida);
  return salida;
}
