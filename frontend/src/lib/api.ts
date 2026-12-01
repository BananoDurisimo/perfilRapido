/**
 * Cliente de la API para el navegador (T19).
 *
 * Todas las llamadas van a `/api/backend/...` (mismo origen): el route handler agrega
 * el token desde la cookie `httpOnly`. Los errores llegan con el formato único de la
 * API (código, mensaje, traza) y se lanzan como `ErrorApi`.
 */

export class ErrorApi extends Error {
  constructor(
    readonly codigo: string,
    mensaje: string,
    readonly estado: number,
    readonly campos: string[] = [],
  ) {
    super(mensaje);
    this.name = "ErrorApi";
  }
}

type Opciones = {
  metodo?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  cuerpo?: unknown;
  archivo?: File;
  señal?: AbortSignal;
};

const MENSAJE_GENERICO = "No se pudo completar la operación. Intente de nuevo.";

export async function api<T>(ruta: string, opciones: Opciones = {}): Promise<T> {
  const { metodo = "GET", cuerpo, archivo, señal } = opciones;
  const cabeceras: Record<string, string> = { Accept: "application/json" };
  let body: BodyInit | undefined;

  if (archivo) {
    // La hoja de vida se envía como cuerpo binario con su nombre en una cabecera (T11).
    cabeceras["Content-Type"] = "application/octet-stream";
    cabeceras["X-Nombre-Archivo"] = encodeURIComponent(archivo.name);
    body = archivo;
  } else if (cuerpo !== undefined) {
    cabeceras["Content-Type"] = "application/json";
    body = JSON.stringify(cuerpo);
  }

  let respuesta: Response;
  try {
    respuesta = await fetch(`/api/backend${ruta}`, {
      method: metodo,
      headers: cabeceras,
      body,
      signal: señal,
      credentials: "same-origin",
    });
  } catch {
    throw new ErrorApi("SIN_CONEXION", "No hay conexión con el servidor.", 0);
  }
  return leerRespuesta<T>(respuesta);
}

export async function leerRespuesta<T>(respuesta: Response): Promise<T> {
  if (respuesta.status === 204) {
    return undefined as T;
  }
  const datos = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    const error = datos?.error;
    throw new ErrorApi(
      error?.codigo ?? "ERROR",
      error?.mensaje ?? MENSAJE_GENERICO,
      respuesta.status,
      error?.campos ?? [],
    );
  }
  return datos as T;
}

/** Mensaje para mostrar al usuario a partir de cualquier error. */
export function mensajeDeError(error: unknown): string {
  return error instanceof ErrorApi ? error.message : MENSAJE_GENERICO;
}

export async function iniciarSesion(
  correo: string,
  contrasena: string,
): Promise<{ rol: string; nombre: string }> {
  const respuesta = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ correo, contrasena }),
    credentials: "same-origin",
  });
  return leerRespuesta(respuesta);
}

export async function cerrarSesion(): Promise<void> {
  await fetch("/api/auth/logout", { method: "POST", credentials: "same-origin" });
}
