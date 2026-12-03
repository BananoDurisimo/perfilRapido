/**
 * Grupos en que se consultan las postulaciones según su análisis. Solo sirven para
 * filtrar: dentro de cada uno el orden es por fecha y el sistema no descarta a nadie.
 */

import type { PostulacionReclutador } from "@/lib/esquemas";

export type Categoria = "alto" | "medio" | "bajo" | "pendiente" | "error" | "revisar";

export const CATEGORIAS: Record<
  Categoria,
  { titulo: string; color: string; incluye: (p: PostulacionReclutador) => boolean }
> = {
  alto: {
    titulo: "Coincidencia alta",
    color: "bg-emerald-500",
    incluye: (p) => p.nivel_coincidencia === "alto",
  },
  medio: {
    titulo: "Coincidencia media",
    color: "bg-amber-400",
    incluye: (p) => p.nivel_coincidencia === "medio",
  },
  bajo: {
    titulo: "Coincidencia baja",
    color: "bg-slate-400",
    incluye: (p) => p.nivel_coincidencia === "bajo",
  },
  pendiente: {
    titulo: "Pendientes",
    color: "bg-sky-500",
    incluye: (p) => p.estado_analisis === "pendiente" || p.estado_analisis === "en_procesamiento",
  },
  error: {
    titulo: "Con error (reintentables)",
    color: "bg-red-500",
    incluye: (p) => p.estado_analisis === "error",
  },
  revisar: {
    titulo: "Perfiles para revisar",
    color: "bg-violet-500",
    // Al cambiar el estado el perfil ya se revisó y sale del grupo; la marca se conserva
    // en la lista y en el detalle.
    incluye: (p) => p.requiere_revision && p.estado === "recibida",
  },
};

export const LISTA_CATEGORIAS = Object.keys(CATEGORIAS) as Categoria[];

export function esCategoria(valor: string | null): valor is Categoria {
  return valor !== null && Object.hasOwn(CATEGORIAS, valor);
}
