/**
 * Protección CSRF (Constitución 6) para los route handlers que cambian datos.
 *
 * Las cookies son `SameSite=Strict`; además se rechaza cualquier petición cuyo origen
 * (cabecera Origin) no sea el propio sitio.
 *
 * Se compara solo el host (dominio y puerto), no el protocolo: detrás del proxy de un
 * proveedor como Render, el navegador usa HTTPS pero Next.js recibe la petición por
 * HTTP, así que `request.nextUrl.origin` empieza por `http://` aunque el sitio sea
 * `https://`. El host público llega en `X-Forwarded-Host` o en `Host`.
 */

import type { NextRequest } from "next/server";

import { errorJson } from "@/lib/api-servidor";

const METODOS_SEGUROS = new Set(["GET", "HEAD", "OPTIONS"]);

function hostDelSitio(request: NextRequest): string {
  const reenviado = request.headers.get("x-forwarded-host")?.split(",")[0]?.trim();
  return (reenviado || request.headers.get("host") || request.nextUrl.host).toLowerCase();
}

function hostDelOrigen(origen: string): string | null {
  try {
    return new URL(origen).host.toLowerCase();
  } catch {
    return null;
  }
}

export function mismoOrigen(request: NextRequest): Response | null {
  if (METODOS_SEGUROS.has(request.method)) {
    return null;
  }
  const origen = request.headers.get("origin");
  if (origen && hostDelOrigen(origen) !== hostDelSitio(request)) {
    return errorJson(403, "ORIGEN_NO_PERMITIDO", "La solicitud no se originó en este sitio.");
  }
  return null;
}
