/**
 * Protección CSRF (Constitución 6) para los route handlers que cambian datos.
 *
 * Las cookies son `SameSite=Strict`; además se rechaza cualquier petición cuyo origen
 * (cabecera Origin) no sea el propio sitio.
 */

import type { NextRequest } from "next/server";

import { errorJson } from "@/lib/api-servidor";

const METODOS_SEGUROS = new Set(["GET", "HEAD", "OPTIONS"]);

export function mismoOrigen(request: NextRequest): Response | null {
  if (METODOS_SEGUROS.has(request.method)) {
    return null;
  }
  const origen = request.headers.get("origin");
  if (origen && origen !== request.nextUrl.origin) {
    return errorJson(403, "ORIGEN_NO_PERMITIDO", "La solicitud no se originó en este sitio.");
  }
  return null;
}
