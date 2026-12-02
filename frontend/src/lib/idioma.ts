/**
 * Idioma de la interfaz: español (por defecto) o inglés.
 *
 * Los textos se escriben en español en el código y esa frase es la clave de la
 * traducción (`traducciones.ts`). La elección se guarda solo en el navegador; el idioma
 * activo vive en <html lang>, que también usan los lectores de pantalla.
 */

import { INGLES, PATRONES_INGLES } from "@/lib/traducciones";

export type Idioma = "es" | "en";
export type Valores = Record<string, string | number>;

const CLAVE = "perfilrapido-idioma";

/** Antes de pintar: evita mostrar un momento la página en español a quien eligió inglés. */
export const SCRIPT_IDIOMA = `(function(){try{if(localStorage.getItem("${CLAVE}")==="en")document.documentElement.lang="en"}catch(e){}})()`;

export function idiomaActual(): Idioma {
  return document.documentElement.lang === "en" ? "en" : "es";
}

export function cambiarIdioma(idioma: Idioma): void {
  document.documentElement.lang = idioma;
  try {
    localStorage.setItem(CLAVE, idioma);
  } catch {
    // Sin almacenamiento el cambio dura hasta recargar la página.
  }
}

/** Avisa cuando cambia el idioma, en esta pestaña o en otra. */
export function suscribirIdioma(alCambiar: () => void): () => void {
  const observador = new MutationObserver(alCambiar);
  observador.observe(document.documentElement, { attributeFilter: ["lang"] });
  const otraPestana = (evento: StorageEvent) => {
    if (evento.key === CLAVE && (evento.newValue === "es" || evento.newValue === "en")) {
      document.documentElement.lang = evento.newValue;
    }
  };
  window.addEventListener("storage", otraPestana);
  return () => {
    observador.disconnect();
    window.removeEventListener("storage", otraPestana);
  };
}

/**
 * Traduce una frase. Lo que no está en el diccionario (por ejemplo, el cargo de una
 * vacante, que escribe el reclutador) se deja igual.
 */
export function traducir(texto: string, idioma: Idioma, valores?: Valores): string {
  let salida = texto;
  if (idioma === "en") {
    const directa = INGLES[texto];
    if (directa !== undefined) {
      salida = directa;
    } else {
      for (const [patron, reemplazo] of PATRONES_INGLES) {
        if (patron.test(texto)) {
          salida = texto.replace(patron, reemplazo);
          break;
        }
      }
    }
  }
  if (!valores) return salida;
  return salida.replace(/\{(\w+)\}/g, (marca, nombre: string) =>
    nombre in valores ? String(valores[nombre]) : marca,
  );
}

/** Fecha con el formato del idioma. */
export function formatearFecha(
  fecha: string,
  idioma: Idioma,
  opciones: Intl.DateTimeFormatOptions = { dateStyle: "medium" },
): string {
  return new Intl.DateTimeFormat(idioma === "en" ? "en-US" : "es-CO", opciones).format(
    new Date(fecha),
  );
}
