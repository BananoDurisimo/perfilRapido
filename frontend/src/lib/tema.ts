/**
 * Tema claro u oscuro.
 *
 * La elección se guarda solo en el navegador (localStorage); sin elección se usa la
 * preferencia del sistema operativo. El tema activo vive en <html data-tema="...">, que
 * `globals.css` usa para redefinir los colores.
 */

export type Tema = "claro" | "oscuro";

const CLAVE = "perfilrapido-tema";
const CONSULTA = "(prefers-color-scheme: dark)";

/**
 * Se ejecuta antes de pintar la página, para que no aparezca un destello claro al cargar
 * en oscuro. Es autocontenido porque corre antes que el resto del código.
 */
export const SCRIPT_TEMA = `(function(){var t=null;try{t=localStorage.getItem("${CLAVE}")}catch(e){}
if(t!=="claro"&&t!=="oscuro"){t=window.matchMedia&&matchMedia("${CONSULTA}").matches?"oscuro":"claro"}
document.documentElement.dataset.tema=t})();`;

function temaGuardado(): Tema | null {
  try {
    const valor = localStorage.getItem(CLAVE);
    return valor === "claro" || valor === "oscuro" ? valor : null;
  } catch {
    return null; // El navegador puede bloquear el almacenamiento.
  }
}

export function temaActual(): Tema {
  return document.documentElement.dataset.tema === "oscuro" ? "oscuro" : "claro";
}

export function cambiarTema(tema: Tema): void {
  document.documentElement.dataset.tema = tema;
  try {
    localStorage.setItem(CLAVE, tema);
  } catch {
    // Sin almacenamiento el cambio dura hasta recargar la página.
  }
}

/** Avisa cuando cambia el tema, por el botón, otra pestaña o el sistema operativo. */
export function suscribirTema(alCambiar: () => void): () => void {
  const observador = new MutationObserver(alCambiar);
  observador.observe(document.documentElement, { attributeFilter: ["data-tema"] });

  const otraPestana = (evento: StorageEvent) => {
    const tema = temaGuardado();
    if (evento.key === CLAVE && tema) document.documentElement.dataset.tema = tema;
  };
  window.addEventListener("storage", otraPestana);

  const sistema = window.matchMedia?.(CONSULTA);
  const sistemaCambio = () => {
    if (!temaGuardado()) {
      document.documentElement.dataset.tema = sistema.matches ? "oscuro" : "claro";
    }
  };
  sistema?.addEventListener("change", sistemaCambio);

  return () => {
    observador.disconnect();
    window.removeEventListener("storage", otraPestana);
    sistema?.removeEventListener("change", sistemaCambio);
  };
}
