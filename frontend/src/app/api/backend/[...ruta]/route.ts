/**
 * Puente entre el navegador y la API (T19).
 *
 * El navegador llama a `/api/backend/<ruta>`; este handler agrega el token de acceso
 * desde la cookie `httpOnly` y reenvía la petición a FastAPI. Si el token venció,
 * renueva la sesión con el token de renovación una sola vez y reintenta.
 *
 * Las rutas que devuelven tokens (inicio de sesión y renovación) no se pueden usar por
 * aquí: solo por `/api/auth/login`, que guarda los tokens en cookies.
 */

import { NextResponse, type NextRequest } from "next/server";

import { cabecerasDelCliente, errorJson, llamarApi } from "@/lib/api-servidor";
import { mismoOrigen } from "@/lib/csrf";
import {
  borrarSesion,
  COOKIE_ACCESO,
  COOKIE_RENOVACION,
  guardarSesion,
  type DatosSesion,
} from "@/lib/sesion";

const RUTAS_BLOQUEADAS = ["auth/login", "auth/renovar", "auth/cerrar-sesion"];
const CABECERAS_REENVIADAS = ["content-type", "x-nombre-archivo", "accept"];
// La API acepta hojas de vida de hasta 5 MB; esto solo evita cargar en memoria algo enorme.
const LIMITE_CUERPO = 6 * 1024 * 1024;

type Contexto = { params: Promise<{ ruta: string[] }> };

async function reenviar(request: NextRequest, contexto: Contexto): Promise<Response> {
  const rechazo = mismoOrigen(request);
  if (rechazo) return rechazo;

  const { ruta } = await contexto.params;
  const camino = ruta.map(encodeURIComponent).join("/");
  if (RUTAS_BLOQUEADAS.some((bloqueada) => camino === bloqueada)) {
    return errorJson(404, "NO_ENCONTRADO", "El recurso solicitado no existe.");
  }
  const destino = `${camino}${request.nextUrl.search}`;

  const cabeceras = new Headers();
  for (const nombre of CABECERAS_REENVIADAS) {
    const valor = request.headers.get(nombre);
    if (valor) cabeceras.set(nombre, valor);
  }
  for (const [nombre, valor] of Object.entries(cabecerasDelCliente(request))) {
    cabeceras.set(nombre, valor);
  }
  const cuerpo = ["GET", "HEAD"].includes(request.method) ? undefined : await leerCuerpo(request);
  if (cuerpo === null) {
    return errorJson(413, "ARCHIVO_DEMASIADO_GRANDE", "La hoja de vida no puede superar 5 MB.");
  }

  const llamar = (token?: string) =>
    llamarApi(destino, { method: request.method, headers: cabeceras, body: cuerpo, token });

  let token = request.cookies.get(COOKIE_ACCESO)?.value;
  let nuevaSesion: DatosSesion | null = null;
  const renovacion = request.cookies.get(COOKIE_RENOVACION)?.value;

  if (!token && renovacion) {
    nuevaSesion = await renovar(renovacion);
    token = nuevaSesion?.token_acceso;
  }
  let respuesta = await llamar(token);

  if (respuesta.status === 401 && renovacion && !nuevaSesion) {
    nuevaSesion = await renovar(renovacion);
    if (nuevaSesion) {
      respuesta = await llamar(nuevaSesion.token_acceso);
    }
  }

  const salida = new NextResponse(respuesta.status === 204 ? null : respuesta.body, {
    status: respuesta.status,
    headers: copiarCabeceras(respuesta),
  });
  if (nuevaSesion) {
    guardarSesion(salida, nuevaSesion);
  } else if (respuesta.status === 401 && renovacion) {
    borrarSesion(salida); // La renovación falló: la sesión terminó.
  }
  return salida;
}

/**
 * Lee el cuerpo por partes y se detiene al pasar el límite (null), en lugar de cargar
 * en memoria cualquier tamaño. Se guarda entero porque puede reenviarse dos veces.
 */
async function leerCuerpo(request: NextRequest): Promise<Uint8Array<ArrayBuffer> | null> {
  if (Number(request.headers.get("content-length")) > LIMITE_CUERPO) return null;
  const lector = request.body?.getReader();
  if (!lector) return new Uint8Array();
  const partes: Uint8Array[] = [];
  let total = 0;
  for (;;) {
    const { done, value } = await lector.read();
    if (done) break;
    total += value.byteLength;
    if (total > LIMITE_CUERPO) {
      await lector.cancel();
      return null;
    }
    partes.push(value);
  }
  const cuerpo = new Uint8Array(total);
  let posicion = 0;
  for (const parte of partes) {
    cuerpo.set(parte, posicion);
    posicion += parte.byteLength;
  }
  return cuerpo;
}

/**
 * Renovaciones en curso o recién hechas, por token de renovación. Si varias peticiones
 * llegan a la vez con el acceso vencido, todas usan la misma renovación: la API toma un
 * token de renovación usado dos veces como robo y cierra todas las sesiones.
 *
 * ponytail: vive en la memoria de este proceso (una instancia de Next.js en Render); con
 * varias instancias habría que dar en la API un margen de segundos al token rotado.
 */
const renovaciones = new Map<string, Promise<DatosSesion | null>>();
const MARGEN_RENOVACION_MS = 30_000;

function renovar(tokenRenovacion: string): Promise<DatosSesion | null> {
  let renovacion = renovaciones.get(tokenRenovacion);
  if (!renovacion) {
    renovacion = pedirRenovacion(tokenRenovacion);
    renovaciones.set(tokenRenovacion, renovacion);
    const olvidar = () => renovaciones.delete(tokenRenovacion);
    renovacion.then((sesion) => (sesion ? setTimeout(olvidar, MARGEN_RENOVACION_MS) : olvidar()));
  }
  return renovacion;
}

async function pedirRenovacion(tokenRenovacion: string): Promise<DatosSesion | null> {
  const respuesta = await llamarApi("/auth/renovar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ token_renovacion: tokenRenovacion }),
  });
  return respuesta.ok ? ((await respuesta.json()) as DatosSesion) : null;
}

function copiarCabeceras(respuesta: Response): Headers {
  const cabeceras = new Headers();
  for (const nombre of ["content-type", "retry-after", "x-traza-id"]) {
    const valor = respuesta.headers.get(nombre);
    if (valor) cabeceras.set(nombre, valor);
  }
  return cabeceras;
}

export const GET = reenviar;
export const POST = reenviar;
export const PUT = reenviar;
export const PATCH = reenviar;
export const DELETE = reenviar;
