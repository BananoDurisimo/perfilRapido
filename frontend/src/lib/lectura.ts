/**
 * Lectura en voz alta de una vacante (RF-07) con la síntesis de voz del dispositivo.
 *
 * Solo se usan voces locales (`localService`): las demás envían el texto a un servicio
 * externo. No se usa el micrófono ni se graba nada.
 */

import { datosDelResumen } from "@/features/vacancies/components/ResumenOferta";
import type { Vacante } from "@/lib/esquemas";
import { traducir, type Idioma } from "@/lib/idioma";
import { enIdioma } from "@/lib/ofertas";

/** Frases largas: algunos navegadores cortan la voz y además se continúa por fragmentos. */
const MAXIMO_FRAGMENTO = 220;
const ESPERA_VOCES_MS = 1500;
const ESPERA_CANCELAR_MS = 80;
const PREFERIDAS: Record<Idioma, string[]> = {
  es: ["es-co", "es-419", "es-us", "es-mx", "es-es"],
  en: ["en-us", "en-gb"],
};

export const COMO_POSTULARSE = [
  "Debe tener su hoja de vida cargada en su perfil, en PDF o DOCX de máximo 5 MB.",
  "Para postularse, use el botón «Postularme» de esta vacante.",
  "Solo puede postularse una vez a cada vacante.",
];

/** Idioma en que están los textos: sin traducción se muestran los originales, en español. */
export function idiomaDeLectura(vacante: Vacante, idioma: Idioma): Idioma {
  return vacante.traducciones?.[idioma] ? idioma : "es";
}

function partir(frase: string): string[] {
  const partes: string[] = [];
  let resto = frase;
  while (resto.length > MAXIMO_FRAGMENTO) {
    const tramo = resto.slice(0, MAXIMO_FRAGMENTO);
    const corte = Math.max(tramo.lastIndexOf(", "), tramo.lastIndexOf(" "));
    const hasta = corte > 0 ? corte + 1 : MAXIMO_FRAGMENTO;
    partes.push(resto.slice(0, hasta).trim());
    resto = resto.slice(hasta).trim();
  }
  return [...partes, resto];
}

/** Frases de un texto, sin viñetas ni líneas vacías. */
export function enFragmentos(texto: string): string[] {
  return texto
    .replace(/([.!?;])\s+/g, "$1\n")
    .split(/\n+/)
    .map((linea) => linea.replace(/^[\s•·*–—-]+/, "").trim())
    .filter((linea) => /[\p{L}\p{N}]/u.test(linea))
    .flatMap(partir);
}

/** Lo que se lee de una vacante, en orden. Los datos que no tiene se omiten. */
export function fragmentosDeVacante(original: Vacante, idioma: Idioma): string[] {
  const lectura = idiomaDeLectura(original, idioma);
  const vacante = enIdioma(original, lectura);
  const t = (texto: string) => traducir(texto, lectura);
  const dato = (titulo: string, valor: string | null | undefined) =>
    valor?.trim() ? [`${t(titulo)}: ${valor.trim()}`] : [];
  const habilidades = vacante.requisitos
    .filter((r) => r.habilidad.trim())
    .map((r) =>
      r.nivel?.trim() ? `${r.habilidad.trim()} (${r.nivel.trim()})` : r.habilidad.trim(),
    );
  const bloques = [
    ...dato("Cargo", vacante.cargo),
    ...datosDelResumen(vacante).flatMap(({ titulo, valor }) => dato(titulo, valor && t(valor))),
    ...dato("Descripción", vacante.descripcion),
    ...dato("Habilidades necesarias", habilidades.join(", ")),
    ...dato("Formación requerida", vacante.formacion_requerida),
    ...dato("Experiencia requerida", vacante.experiencia_requerida),
    ...dato("Cómo postularse", COMO_POSTULARSE.map(t).join(" ")),
  ];
  return bloques.flatMap(enFragmentos);
}

export const admiteLectura = () =>
  typeof window !== "undefined" &&
  "speechSynthesis" in window &&
  "SpeechSynthesisUtterance" in window;

/** Voz local del idioma, o null. Android escribe el código con guion bajo (es_CO). */
export function elegirVoz(
  voces: SpeechSynthesisVoice[],
  idioma: Idioma,
): SpeechSynthesisVoice | null {
  const codigo = (v: SpeechSynthesisVoice) => v.lang.toLowerCase().replace("_", "-");
  const locales = voces.filter((v) => v.localService && codigo(v).split("-")[0] === idioma);
  for (const preferida of PREFERIDAS[idioma]) {
    const voz = locales.find((v) => codigo(v) === preferida);
    if (voz) return voz;
  }
  return locales[0] ?? null;
}

/** Algunos navegadores cargan las voces después de la página. */
function vocesDisponibles(): Promise<SpeechSynthesisVoice[]> {
  const sintesis = window.speechSynthesis;
  const voces = sintesis.getVoices();
  if (voces.length > 0) return Promise.resolve(voces);
  return new Promise((resolver) => {
    const terminar = () => {
      clearTimeout(limite);
      sintesis.removeEventListener?.("voiceschanged", terminar);
      resolver(sintesis.getVoices());
    };
    const limite = setTimeout(terminar, ESPERA_VOCES_MS);
    sintesis.addEventListener?.("voiceschanged", terminar);
  });
}

export type EstadoLectura = "detenida" | "leyendo" | "pausada" | "terminada" | "error" | "sin-voz";

/** Solo se lee una vacante a la vez en toda la página. */
let activo: Lector | null = null;

function activar(lector: Lector) {
  if (activo !== lector) activo?.detener();
  activo = lector;
}

const esperar = (ms: number) => new Promise((resolver) => setTimeout(resolver, ms));

/**
 * Lee los fragmentos uno tras otro. Pausar cancela la voz y recuerda el fragmento, porque
 * `speechSynthesis.pause()` no funciona en Android.
 */
export class Lector {
  private indice = 0;
  // Cada reproducción tiene su turno: los eventos de una anterior se ignoran.
  private turno = 0;
  private voz: SpeechSynthesisVoice | null = null;
  // Sin una referencia, Chrome puede descartar la locución y no avisar que terminó.
  private locucion: SpeechSynthesisUtterance | null = null;

  constructor(
    private readonly fragmentos: string[],
    private readonly idioma: Idioma,
    private readonly avisar: (estado: EstadoLectura) => void,
  ) {}

  desdeElInicio() {
    this.indice = 0;
    this.continuar();
  }

  async continuar() {
    activar(this);
    const habiaVoz = this.locucion !== null;
    const turno = this.silenciar();
    this.avisar("leyendo");
    // Safari ignora la voz nueva si se pide justo después de cancelar la anterior.
    if (habiaVoz) {
      await esperar(ESPERA_CANCELAR_MS);
      if (turno !== this.turno) return;
    }
    this.voz ??= elegirVoz(window.speechSynthesis.getVoices(), this.idioma);
    if (!this.voz) {
      const voces = await vocesDisponibles();
      if (turno !== this.turno) return;
      this.voz = elegirVoz(voces, this.idioma);
    }
    if (!this.voz) {
      this.avisar("sin-voz");
      return;
    }
    this.leer(turno);
  }

  pausar() {
    this.silenciar();
    this.avisar("pausada");
  }

  detener() {
    this.silenciar();
    this.indice = 0;
    if (activo === this) activo = null;
    this.avisar("detenida");
  }

  /** Calla la voz sin avisar (por ejemplo, al salir de la página). */
  cerrar() {
    if (activo !== this) return;
    this.silenciar();
    activo = null;
  }

  private silenciar(): number {
    this.turno += 1;
    if (this.locucion) window.speechSynthesis.cancel();
    this.locucion = null;
    return this.turno;
  }

  private leer(turno: number) {
    if (turno !== this.turno) return;
    if (this.indice >= this.fragmentos.length) {
      this.locucion = null;
      this.indice = 0;
      if (activo === this) activo = null;
      this.avisar("terminada");
      return;
    }
    const locucion = new SpeechSynthesisUtterance(this.fragmentos[this.indice]);
    locucion.voice = this.voz;
    locucion.lang = this.voz?.lang ?? this.idioma;
    locucion.onend = () => {
      if (turno !== this.turno) return;
      this.indice += 1;
      this.leer(turno);
    };
    locucion.onerror = () => {
      if (turno !== this.turno) return;
      this.silenciar();
      this.avisar("error");
    };
    this.locucion = locucion;
    window.speechSynthesis.speak(locucion);
  }
}
