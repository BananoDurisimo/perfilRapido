/**
 * Comprueba que toda la interfaz se puede traducir: recorre el código de las pantallas y
 * falla si hay un texto sin t() o <T>, o una frase sin su traducción al inglés.
 */

import { readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

import ts from "typescript";
import { describe, expect, it } from "vitest";

import { traducir } from "@/lib/idioma";
import { INGLES } from "@/lib/traducciones";

const COMPONENTES_TEXTO = new Set(["T", "TextoFijo", "Columna"]);
const SRC = path.resolve(__dirname, "..");
// Nombres propios y símbolos: se ven igual en los dos idiomas.
const SIN_TRADUCIR = new Set(["PerfilRápido"]);
const ATRIBUTOS = new Set([
  "etiqueta",
  "ayuda",
  "placeholder",
  "aria-label",
  "title",
  "descripcion",
  "alt",
]);
// Su texto ya está en el idioma de destino.
const EXCEPTUADOS = new Set(["BotonIdioma.tsx"]);

function archivos(carpeta: string, extension: string): string[] {
  return readdirSync(carpeta).flatMap((nombre) => {
    const ruta = path.join(carpeta, nombre);
    if (statSync(ruta).isDirectory()) return archivos(ruta, extension);
    return ruta.endsWith(extension) && !ruta.includes(".test.") ? [ruta] : [];
  });
}

const tieneTexto = (s: string) => /[A-Za-zÁÉÍÓÚáéíóúñÑ]{2,}/.test(s);
const enUnaLinea = (s: string) =>
  s
    .replace(/&quot;/g, '"')
    .replace(/\s+/g, " ")
    .trim();

function revisar(ruta: string) {
  const codigo = ts.createSourceFile(
    ruta,
    readFileSync(ruta, "utf8"),
    ts.ScriptTarget.Latest,
    true,
    ts.ScriptKind.TSX,
  );
  const claves: string[] = [];
  const sueltos: string[] = [];

  const literales = (nodo: ts.Node) => {
    if (ts.isStringLiteralLike(nodo) && tieneTexto(nodo.text)) claves.push(nodo.text);
    // En una condición solo interesan los textos posibles, no lo que se compara.
    if (ts.isConditionalExpression(nodo)) {
      literales(nodo.whenTrue);
      literales(nodo.whenFalse);
    } else if (!ts.isCallExpression(nodo) && !ts.isElementAccessExpression(nodo)) {
      ts.forEachChild(nodo, literales);
    }
  };

  const visitar = (nodo: ts.Node) => {
    if (ts.isCallExpression(nodo) && nodo.expression.getText() === "t" && nodo.arguments[0]) {
      literales(nodo.arguments[0]);
    }
    if (ts.isJsxText(nodo)) {
      const texto = enUnaLinea(nodo.text);
      const padre = nodo.parent;
      if (ts.isJsxElement(padre) && COMPONENTES_TEXTO.has(padre.openingElement.tagName.getText())) {
        if (texto) claves.push(texto);
      } else if (tieneTexto(texto) && !SIN_TRADUCIR.has(texto)) {
        sueltos.push(`${path.relative(SRC, ruta)}: ${texto}`);
      }
    }
    // {condición ? "Una frase" : "Otra"} dentro de <T> o <TextoFijo>.
    if (
      ts.isJsxExpression(nodo) &&
      ts.isJsxElement(nodo.parent) &&
      COMPONENTES_TEXTO.has(nodo.parent.openingElement.tagName.getText()) &&
      nodo.expression
    ) {
      literales(nodo.expression);
    }
    if (
      ts.isJsxAttribute(nodo) &&
      ATRIBUTOS.has(nodo.name.getText()) &&
      nodo.initializer &&
      ts.isStringLiteral(nodo.initializer)
    ) {
      sueltos.push(`${path.relative(SRC, ruta)}: ${nodo.name.getText()}=${nodo.initializer.text}`);
    }
    // Títulos de página y textos que se definen aparte y se traducen al mostrarlos.
    if (
      ts.isPropertyAssignment(nodo) &&
      ts.isStringLiteral(nodo.initializer) &&
      ["title", "titulo", "texto", "nivel", "detalle", "message", "error", "Icono"].includes(
        nodo.name.getText(),
      ) &&
      /[A-ZÁÉÍÓÚ¿]/.test(nodo.initializer.text[0] ?? "")
    ) {
      claves.push(...nodo.initializer.text.split(" · "));
    }
    ts.forEachChild(nodo, visitar);
  };
  visitar(codigo);
  return { claves, sueltos };
}

describe("traducción al inglés", () => {
  const rutas = archivos(SRC, ".tsx").filter((r) => !EXCEPTUADOS.has(path.basename(r)));
  const revisados = rutas.map(revisar);

  it("ningún texto de las pantallas queda fuera de t() o <T>", () => {
    expect(revisados.flatMap((r) => r.sueltos)).toEqual([]);
  });

  it("todas las frases tienen traducción", () => {
    const claves = new Set(revisados.flatMap((r) => r.claves));
    expect(claves.size).toBeGreaterThan(200);
    const faltan = [...claves].filter((c) => !SIN_TRADUCIR.has(c) && !(c in INGLES));
    // "PerfilRápido · …" del pie de página es una sola frase, no un título de pestaña.
    expect(faltan).toEqual([]);
  });

  it("los mensajes de validación y las etiquetas de estado tienen traducción", () => {
    const esquemas = readFileSync(path.join(SRC, "lib/esquemas.ts"), "utf8");
    const frases = [...esquemas.matchAll(/"([A-ZÁÉÍÓÚ][^"]*)"/g)].map((m) => m[1]);
    expect(frases.length).toBeGreaterThan(20);
    expect(frases.filter((f) => !(f in INGLES))).toEqual([]);
  });

  it("las variables de una frase son las mismas en los dos idiomas", () => {
    const variables = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort();
    for (const [espanol, ingles] of Object.entries(INGLES)) {
      expect(variables(ingles), espanol).toEqual(variables(espanol));
    }
  });
});

describe("traducir", () => {
  it("en español deja la frase y reemplaza las variables", () => {
    expect(traducir("Paso {numero}", "es", { numero: 2 })).toBe("Paso 2");
  });

  it("en inglés usa el diccionario y los patrones de la API", () => {
    expect(traducir("Paso {numero}", "en", { numero: 2 })).toBe("Step 2");
    expect(traducir("Demasiados intentos. Intente de nuevo en 5 minuto(s).", "en")).toBe(
      "Too many attempts. Try again in 5 minute(s).",
    );
  });

  it("lo que escribe un usuario no se traduce", () => {
    expect(traducir("Contador junior", "en")).toBe("Contador junior");
  });
});
