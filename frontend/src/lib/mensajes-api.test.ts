/**
 * Los mensajes de error de la API llegan en español y la interfaz los traduce con el
 * diccionario, buscando la frase exacta. Si en el backend cambia o se agrega un mensaje,
 * esta prueba falla hasta que se agregue su traducción (antes se veía en español).
 */

import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { INGLES } from "@/lib/traducciones";

const APP = path.resolve(__dirname, "../../../backend/app");
// Donde se definen los errores: dominio, casos de uso y el formato de errores de la API.
const CARPETAS = ["domain", "application", path.join("interfaces", "api", "errors.py")];
// "CODIGO", "Mensaje" (el mensaje puede venir partido en varias líneas).
const ERROR = /"([A-Z][A-Z_]{2,})",\s*((?:"(?:[^"\\]|\\.)*"\s*)+)\)/g;

function archivosPython(ruta: string): string[] {
  if (!statSync(ruta).isDirectory()) return [ruta];
  return readdirSync(ruta).flatMap((nombre) =>
    nombre.endsWith(".py") || !nombre.includes(".") ? archivosPython(path.join(ruta, nombre)) : [],
  );
}

function mensajesDeError(): { codigo: string; mensaje: string }[] {
  return CARPETAS.flatMap((carpeta) => archivosPython(path.join(APP, carpeta))).flatMap((archivo) =>
    [...readFileSync(archivo, "utf-8").matchAll(ERROR)].map(([, codigo, partes]) => ({
      codigo,
      mensaje: [...partes.matchAll(/"((?:[^"\\]|\\.)*)"/g)].map((p) => p[1]).join(""),
    })),
  );
}

describe("mensajes de error de la API", () => {
  it("encuentra los mensajes del backend", () => {
    expect(mensajesDeError().length).toBeGreaterThan(20);
  });

  it("todos tienen traducción al inglés", () => {
    const sinTraduccion = mensajesDeError().filter(({ mensaje }) => !(mensaje in INGLES));
    expect(sinTraduccion).toEqual([]);
  });
});
