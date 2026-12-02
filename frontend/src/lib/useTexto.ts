"use client";

import { useCallback, useSyncExternalStore } from "react";

import { idiomaActual, suscribirIdioma, traducir, type Idioma, type Valores } from "@/lib/idioma";

/** El servidor no conoce la elección: se hidrata en español y luego se corrige. */
export function useIdioma(): Idioma {
  return useSyncExternalStore<Idioma>(suscribirIdioma, idiomaActual, () => "es");
}

/** Función para traducir: `t("Hola, {nombre}", { nombre })`. */
export function useTexto() {
  const idioma = useIdioma();
  return useCallback(
    (texto: string, valores?: Valores) => traducir(texto, idioma, valores),
    [idioma],
  );
}
