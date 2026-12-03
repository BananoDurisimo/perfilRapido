/**
 * Cambios que afectan toda la pantalla (idioma y tema) con un fundido, si el navegador lo
 * admite y la persona no pidió reducir el movimiento. Si no, el cambio es inmediato.
 */

export type TipoTransicion = "idioma" | "tema";

/** Lo que tarda React en volver a pintar los textos, con margen. */
const ESPERA_MS = 40;

export function movimientoReducido(): boolean {
  return (
    typeof window.matchMedia !== "function" ||
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

export function transicionar(cambio: () => void, tipo: TipoTransicion): void {
  const raiz = document.documentElement;
  // Con una transición en curso, el segundo cambio es directo.
  if (
    typeof document.startViewTransition !== "function" ||
    movimientoReducido() ||
    raiz.dataset.transicion
  ) {
    cambio();
    return;
  }
  raiz.dataset.transicion = tipo;
  const transicion = document.startViewTransition(async () => {
    cambio();
    await new Promise((listo) => setTimeout(listo, ESPERA_MS));
  });
  // Si el navegador la omite (por ejemplo, la pestaña se oculta), el cambio ya se aplicó.
  transicion.ready.catch(() => {});
  transicion.finished
    .catch(() => {})
    .finally(() => {
      delete raiz.dataset.transicion;
    });
}

/** Espera mínima para que una animación alcance a verse. */
export const esperar = (ms: number) => new Promise<void>((listo) => setTimeout(listo, ms));
