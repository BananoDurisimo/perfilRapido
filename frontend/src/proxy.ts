/**
 * Protección de rutas por rol (T19). En Next.js 16 reemplaza a `middleware.ts`.
 *
 * - Sin sesión, una ruta protegida redirige a /login (y vuelve después de ingresar).
 * - Con sesión, cada rol solo abre sus rutas; las de otro rol lo llevan a su inicio.
 * - La autorización real la hace la API: esto solo orienta la navegación.
 */

import { NextResponse, type NextRequest } from "next/server";

import { esRol, esRutaDeAcceso, INICIO_POR_ROL, rolDeRuta } from "@/lib/rutas";
import { COOKIE_RENOVACION, COOKIE_ROL } from "@/lib/sesion";

export function proxy(request: NextRequest) {
  const ruta = request.nextUrl.pathname;
  const rol = request.cookies.get(COOKIE_ROL)?.value;
  const conSesion = Boolean(request.cookies.get(COOKIE_RENOVACION)?.value) && esRol(rol);

  if (esRutaDeAcceso(ruta)) {
    return conSesion ? redirigir(request, INICIO_POR_ROL[rol]) : NextResponse.next();
  }

  const rolRequerido = rolDeRuta(ruta);
  if (rolRequerido === null) {
    return NextResponse.next();
  }
  if (!conSesion) {
    const login = new URL("/login", request.url);
    login.searchParams.set("siguiente", ruta + request.nextUrl.search);
    return NextResponse.redirect(login);
  }
  if (rol !== rolRequerido) {
    return redirigir(request, INICIO_POR_ROL[rol]);
  }
  return NextResponse.next();
}

function redirigir(request: NextRequest, destino: string) {
  return NextResponse.redirect(new URL(destino, request.url));
}

export const config = {
  matcher: [
    "/vacantes/:path*",
    "/perfil/:path*",
    "/postulaciones/:path*",
    "/reclutador/:path*",
    "/admin/:path*",
    "/login",
    "/registro",
  ],
};
