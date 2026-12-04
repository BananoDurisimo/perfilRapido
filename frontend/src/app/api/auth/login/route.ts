/**
 * Inicio de sesión (T19). Llama a la API y guarda los tokens en cookies `httpOnly`;
 * al navegador solo le devuelve el rol y el nombre, nunca los tokens.
 */

import { NextResponse, type NextRequest } from "next/server";

import { cabecerasDelCliente, llamarApi } from "@/lib/api-servidor";
import { mismoOrigen } from "@/lib/csrf";
import { guardarSesion, type DatosSesion } from "@/lib/sesion";

export async function POST(request: NextRequest) {
  const rechazo = mismoOrigen(request);
  if (rechazo) return rechazo;

  const respuesta = await llamarApi("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json", ...cabecerasDelCliente(request) },
    body: await request.text(),
  });
  const datos = await respuesta.json().catch(() => null);
  if (!respuesta.ok || !datos) {
    return NextResponse.json(datos, {
      status: respuesta.status,
      headers: copiarRetryAfter(respuesta),
    });
  }

  const sesion = datos as DatosSesion & { nombre: string };
  const salida = NextResponse.json({ rol: sesion.rol, nombre: sesion.nombre });
  guardarSesion(salida, sesion);
  return salida;
}

function copiarRetryAfter(respuesta: Response): HeadersInit {
  const reintento = respuesta.headers.get("Retry-After");
  return reintento ? { "Retry-After": reintento } : {};
}
