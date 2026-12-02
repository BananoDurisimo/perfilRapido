"use client";

/** Traduce el título de la pestaña y muestra la página cuando el idioma ya está aplicado. */

import { useEffect, useRef } from "react";

import { traducir } from "@/lib/idioma";
import { useIdioma } from "@/lib/useTexto";

const SEPARADOR = " · ";

export function IdiomaDocumento() {
  const idioma = useIdioma();
  const original = useRef({ espanol: "", puesto: "" });

  useEffect(() => {
    const raiz = document.documentElement;
    raiz.dataset.idiomaListo = "si";

    function traducirTitulo() {
      const actual = original.current;
      // Next.js puso un título nuevo (siempre en español): se recuerda para poder volver.
      if (document.title !== actual.puesto) actual.espanol = document.title;
      actual.puesto = actual.espanol
        .split(SEPARADOR)
        .map((parte) => traducir(parte, idioma))
        .join(SEPARADOR);
      if (document.title !== actual.puesto) document.title = actual.puesto;
    }

    traducirTitulo();
    const observador = new MutationObserver(traducirTitulo);
    observador.observe(document.head, { childList: true, subtree: true, characterData: true });
    return () => observador.disconnect();
  }, [idioma]);

  return null;
}
