"use client";

import { useTexto } from "@/lib/useTexto";

/** Texto traducible para usar dentro de componentes de servidor. */
export function T({ children }: { children: string }) {
  return <>{useTexto()(children)}</>;
}
