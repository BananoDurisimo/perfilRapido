/**
 * Íconos de línea en SVG (sin dependencias). Son decorativos: llevan aria-hidden y
 * siempre acompañan un texto.
 */

import type { SVGProps } from "react";

type Props = SVGProps<SVGSVGElement>;

function Icono({ children, className = "h-5 w-5", ...props }: Props) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
      className={className}
      {...props}
    >
      {children}
    </svg>
  );
}

export const IconoCheck = (p: Props) => (
  <Icono {...p}>
    <path d="M20 6 9 17l-5-5" />
  </Icono>
);

export const IconoAlerta = (p: Props) => (
  <Icono {...p}>
    <path d="M12 9v4M12 17h.01" />
    <path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z" />
  </Icono>
);

export const IconoInfo = (p: Props) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 11v5M12 8h.01" />
  </Icono>
);

export const IconoMaletin = (p: Props) => (
  <Icono {...p}>
    <rect x="3" y="7" width="18" height="13" rx="2" />
    <path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18" />
  </Icono>
);

export const IconoUsuario = (p: Props) => (
  <Icono {...p}>
    <circle cx="12" cy="8" r="4" />
    <path d="M4 21a8 8 0 0 1 16 0" />
  </Icono>
);

export const IconoUsuarios = (p: Props) => (
  <Icono {...p}>
    <circle cx="9" cy="8" r="3.5" />
    <path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5a6.5 6.5 0 0 1 3.5 5.5" />
  </Icono>
);

export const IconoDocumento = (p: Props) => (
  <Icono {...p}>
    <path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Z" />
    <path d="M14 3v5h5M9 13h6M9 17h6" />
  </Icono>
);

export const IconoSubir = (p: Props) => (
  <Icono {...p}>
    <path d="M12 16V4M7 9l5-5 5 5" />
    <path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" />
  </Icono>
);

export const IconoBuscar = (p: Props) => (
  <Icono {...p}>
    <circle cx="11" cy="11" r="7" />
    <path d="m20 20-3.5-3.5" />
  </Icono>
);

export const IconoGrafico = (p: Props) => (
  <Icono {...p}>
    <path d="M4 20V10M10 20V4M16 20v-8M22 20H2" />
  </Icono>
);

export const IconoEscudo = (p: Props) => (
  <Icono {...p}>
    <path d="M12 3 4 6v6c0 5 3.4 8.5 8 9 4.6-.5 8-4 8-9V6Z" />
    <path d="m9 12 2 2 4-4" />
  </Icono>
);

export const IconoChispa = (p: Props) => (
  <Icono {...p}>
    <path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6" />
  </Icono>
);

export const IconoReloj = (p: Props) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="9" />
    <path d="M12 7v5l3 2" />
  </Icono>
);

export const IconoSalir = (p: Props) => (
  <Icono {...p}>
    <path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 17l-5-5 5-5M5 12h11" />
  </Icono>
);

export const IconoFlecha = (p: Props) => (
  <Icono {...p}>
    <path d="M5 12h14M13 6l6 6-6 6" />
  </Icono>
);

export const IconoFlechaIzquierda = (p: Props) => (
  <Icono {...p}>
    <path d="M19 12H5M11 18l-6-6 6-6" />
  </Icono>
);

export const IconoMas = (p: Props) => (
  <Icono {...p}>
    <path d="M12 5v14M5 12h14" />
  </Icono>
);

export const IconoLista = (p: Props) => (
  <Icono {...p}>
    <path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01" />
  </Icono>
);

export const IconoSol = (p: Props) => (
  <Icono {...p}>
    <circle cx="12" cy="12" r="4" />
    <path d="M12 2.5v2M12 19.5v2M4.6 4.6 6 6M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4" />
  </Icono>
);

export const IconoLuna = (p: Props) => (
  <Icono {...p}>
    <path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z" />
  </Icono>
);

export const IconoDinero = (p: Props) => (
  <Icono {...p}>
    <rect x="3" y="6" width="18" height="12" rx="2" />
    <circle cx="12" cy="12" r="2.5" />
    <path d="M6.5 12h.01M17.5 12h.01" />
  </Icono>
);

export const IconoUbicacion = (p: Props) => (
  <Icono {...p}>
    <path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11Z" />
    <circle cx="12" cy="10" r="2.5" />
  </Icono>
);

export const IconoAudio = (p: Props) => (
  <Icono {...p}>
    <path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5H4z" />
    <path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11" />
  </Icono>
);

export const IconoPausa = (p: Props) => (
  <Icono {...p}>
    <path d="M9 6v12M15 6v12" />
  </Icono>
);

export const IconoDetener = (p: Props) => (
  <Icono {...p}>
    <rect x="6.5" y="6.5" width="11" height="11" rx="1.5" />
  </Icono>
);

export const IconoReiniciar = (p: Props) => (
  <Icono {...p}>
    <path d="M5 12a7 7 0 1 0 2.2-5.1L5 9" />
    <path d="M5 4.5V9h4.5" />
  </Icono>
);

/** Marca de PerfilRápido: un perfil dentro de un documento con un destello. */
export function Marca({ className = "h-8 w-8" }: { className?: string }) {
  return (
    <span
      aria-hidden="true"
      className={`relative inline-flex items-center justify-center rounded-xl bg-gradient-to-br from-marca-500 via-marca-700 to-marca-900 text-white shadow-md shadow-marca-900/20 ring-1 ring-white/10 ${className}`}
    >
      <svg viewBox="0 0 24 24" className="h-[58%] w-[58%]" fill="none" stroke="currentColor">
        <circle cx="10" cy="9" r="3.2" strokeWidth={2} />
        <path d="M4.5 18.5a5.5 5.5 0 0 1 11 0" strokeWidth={2} strokeLinecap="round" />
        <path
          d="M15.5 7.5l1.8 1.8 3.4-3.6"
          strokeWidth={2}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
      <span className="absolute -right-0.5 -bottom-0.5 h-2.5 w-2.5 rounded-full bg-emerald-400 ring-2 ring-superficie" />
    </span>
  );
}
