/**
 * Llamadas del servidor de Next.js a la API de FastAPI (T19).
 *
 * La URL de la API se toma de API_BASE_URL (ver .env.example). Solo para uso en el
 * servidor: el navegador nunca habla directamente con la API.
 */

export function urlApi(ruta: string): string {
  let base = (process.env.API_BASE_URL || "http://localhost:8000").replace(/\/+$/, "");
  // Render entrega la dirección interna como "host:puerto", sin esquema.
  if (!base.includes("://")) base = `http://${base}`;
  return `${base}/${ruta.replace(/^\/+/, "")}`;
}

/**
 * IP del navegador para los límites de intentos de la API. La API solo la acepta si
 * llega con la clave compartida CLAVE_PROXY; sin ella, todas las peticiones contarían
 * como una sola IP (la de este servidor).
 *
 * ponytail: se toma True-Client-IP (lo pone el proxy de Render) o el primer valor de
 * X-Forwarded-For. Si el proveedor cambia, ajustar aquí qué cabecera es confiable.
 */
export function cabecerasDelCliente(request: Request): Record<string, string> {
  const clave = process.env.CLAVE_PROXY;
  const ip =
    request.headers.get("true-client-ip") ||
    request.headers.get("x-forwarded-for")?.split(",")[0]?.trim();
  return clave && ip ? { "X-Cliente-IP": ip, "X-Clave-Proxy": clave } : {};
}

/** Respuesta de error con el formato único de la API (T05). */
export function errorJson(estado: number, codigo: string, mensaje: string): Response {
  return Response.json({ error: { codigo, mensaje, traza_id: null } }, { status: estado });
}

export async function llamarApi(
  ruta: string,
  init: RequestInit & { token?: string } = {},
): Promise<Response> {
  const { token, headers, ...resto } = init;
  const cabeceras = new Headers(headers);
  if (token) {
    cabeceras.set("Authorization", `Bearer ${token}`);
  }
  try {
    return await fetch(urlApi(ruta), { ...resto, headers: cabeceras, cache: "no-store" });
  } catch {
    return errorJson(
      503,
      "API_NO_DISPONIBLE",
      "No se pudo conectar con el servidor. Intente de nuevo en unos minutos.",
    );
  }
}
