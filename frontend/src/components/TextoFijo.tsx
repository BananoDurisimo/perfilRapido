"use client";

import { traducir, type Valores } from "@/lib/idioma";
import { useIdioma } from "@/lib/useTexto";

/**
 * Texto traducible que ocupa siempre lo mismo: reserva el espacio de la versión más larga
 * de los dos idiomas, para que los botones no cambien de tamaño ni de posición al cambiar
 * de idioma. `bloque` es para párrafos: reserva el alto.
 */
export function TextoFijo({
  children,
  valores,
  bloque = false,
  className = "",
}: {
  children: string;
  valores?: Valores;
  bloque?: boolean;
  className?: string;
}) {
  const idioma = useIdioma();
  return (
    <span
      className={`texto-fijo ${bloque ? "texto-fijo-bloque" : ""} ${className}`}
      data-alterno={traducir(children, idioma === "en" ? "es" : "en", valores)}
    >
      <span>{traducir(children, idioma, valores)}</span>
    </span>
  );
}
