/** Textos de las vacantes en el idioma de la interfaz y búsqueda en la lista. */

import {
  ETIQUETAS_JORNADA,
  ETIQUETAS_MODALIDAD,
  ETIQUETAS_TIPO_CONTRATO,
  type Vacante,
} from "@/lib/esquemas";
import { traducir, type Idioma } from "@/lib/idioma";

/** La oferta con sus textos en el idioma; sin traducción se conservan los originales. */
export function enIdioma<O extends { traducciones?: Partial<Record<Idioma, object>> | null }>(
  oferta: O,
  idioma: Idioma,
): O {
  const textos = oferta.traducciones?.[idioma];
  return textos ? { ...oferta, ...textos } : oferta;
}

/** Cargo de la vacante de una postulación en el idioma de la interfaz. */
export function cargoEnIdioma(
  postulacion: { cargo: string; cargo_traducido?: Partial<Record<Idioma, string>> | null },
  idioma: Idioma,
): string {
  return postulacion.cargo_traducido?.[idioma] ?? postulacion.cargo;
}

/** Sin tildes ni mayúsculas, para comparar. */
export function normalizar(texto: string): string {
  return texto
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();
}

/** Todo lo que se puede buscar de una vacante, en los dos idiomas. */
export function textoBuscable(vacante: Vacante): string {
  const etiquetas = [
    vacante.tipo_contrato && ETIQUETAS_TIPO_CONTRATO[vacante.tipo_contrato],
    vacante.jornada && ETIQUETAS_JORNADA[vacante.jornada],
    vacante.modalidad && ETIQUETAS_MODALIDAD[vacante.modalidad],
  ].filter((e) => e !== null);
  const versiones = [vacante, enIdioma(vacante, "es"), enIdioma(vacante, "en")];
  return normalizar(
    [
      ...versiones.flatMap((v) => [
        v.cargo,
        v.descripcion,
        v.formacion_requerida,
        v.experiencia_requerida,
        v.salario,
        ...v.requisitos.map((r) => r.habilidad),
      ]),
      ...etiquetas,
      ...etiquetas.map((e) => traducir(e, "en")),
    ].join(" \n "),
  );
}

/** Coincide si contiene todas las palabras escritas, en cualquier orden. */
export function coincideBusqueda(texto: string, busqueda: string): boolean {
  return normalizar(busqueda)
    .split(/\s+/)
    .every((palabra) => texto.includes(palabra));
}
