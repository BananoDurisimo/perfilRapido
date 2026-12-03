"use client";

import { useEffect, useState } from "react";

import { movimientoReducido } from "@/lib/transicion";

const DURACION_MS = 700;

/** Número que sube hasta su valor (sin animación si se pidió reducir el movimiento). */
export function Contador({ valor }: { valor: number }) {
  const [visible, setVisible] = useState(() =>
    typeof window === "undefined" || movimientoReducido() ? valor : 0,
  );

  useEffect(() => {
    const duracion = movimientoReducido() ? 0 : DURACION_MS;
    let inicio: number | null = null;
    let cuadro = requestAnimationFrame(function avanzar(ahora) {
      inicio ??= ahora;
      const avance = duracion === 0 ? 1 : Math.min(1, (ahora - inicio) / duracion);
      setVisible(Math.round(valor * (1 - (1 - avance) ** 3)));
      if (avance < 1) cuadro = requestAnimationFrame(avanzar);
    });
    return () => cancelAnimationFrame(cuadro);
  }, [valor]);

  return <span className="tabular-nums">{visible}</span>;
}
