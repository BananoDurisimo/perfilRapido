/** Insignias de estado con texto; el color solo refuerza el significado. */

import { T } from "@/components/T";
import { Insignia } from "@/components/ui";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  ETIQUETAS_ESTADO_VACANTE,
  type EstadoPostulacion,
  type Vacante,
} from "@/lib/esquemas";

const TONO_POSTULACION = {
  recibida: "azul",
  en_revision: "ambar",
  seleccionada: "verde",
  no_seleccionada: "gris",
} as const;

const TONO_VACANTE = { borrador: "gris", publicada: "verde", cerrada: "rojo" } as const;

export function InsigniaPostulacion({ estado }: { estado: EstadoPostulacion }) {
  return (
    <Insignia tono={TONO_POSTULACION[estado]}>
      <T>{ETIQUETAS_ESTADO_POSTULACION[estado]}</T>
    </Insignia>
  );
}

export function InsigniaVacante({ estado }: { estado: Vacante["estado"] }) {
  return (
    <Insignia tono={TONO_VACANTE[estado]}>
      <T>{ETIQUETAS_ESTADO_VACANTE[estado]}</T>
    </Insignia>
  );
}

/** Lista de habilidades como chips. */
export function Habilidades({ nombres, etiqueta }: { nombres: string[]; etiqueta: string }) {
  if (nombres.length === 0) return null;
  return (
    <ul aria-label={etiqueta} className="flex flex-wrap gap-1.5">
      {nombres.map((nombre) => (
        <li
          key={nombre}
          className="rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700"
        >
          {nombre}
        </li>
      ))}
    </ul>
  );
}
