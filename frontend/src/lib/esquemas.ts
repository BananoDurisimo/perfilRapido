/**
 * Esquemas Zod compartidos (T19): validan los formularios en el navegador con las
 * mismas reglas que Pydantic en la API. La API vuelve a validar todo.
 */

import { z } from "zod";

const correo = z
  .string()
  .trim()
  .min(1, "Escriba su correo.")
  .max(254, "El correo es demasiado largo.")
  .regex(/^[^@\s]+@[^@\s]+\.[^@\s]+$/, "Escriba un correo válido.");

const contrasenaNueva = z
  .string()
  .min(8, "La contraseña debe tener al menos 8 caracteres.")
  .max(128, "La contraseña no puede superar 128 caracteres.");

export const esquemaLogin = z.object({
  correo,
  contrasena: z.string().min(1, "Escriba su contraseña."),
});

export const esquemaRegistro = z
  .object({
    nombre: z
      .string()
      .trim()
      .min(2, "Escriba su nombre.")
      .max(150, "El nombre es demasiado largo."),
    correo,
    contrasena: contrasenaNueva,
    confirmacion: z.string(),
    acepta_politica: z.literal(true, {
      error: "Debe aceptar la política de tratamiento de datos para crear la cuenta.",
    }),
  })
  .refine((datos) => datos.contrasena === datos.confirmacion, {
    message: "Las contraseñas no coinciden.",
    path: ["confirmacion"],
  });

export const esquemaCorreo = z.object({ correo });

export const esquemaRestablecer = z
  .object({ nueva_contrasena: contrasenaNueva, confirmacion: z.string() })
  .refine((datos) => datos.nueva_contrasena === datos.confirmacion, {
    message: "Las contraseñas no coinciden.",
    path: ["confirmacion"],
  });

const TIPOS_CONTRATO = [
  "termino_indefinido",
  "termino_fijo",
  "obra_o_labor",
  "prestacion_de_servicios",
  "aprendizaje",
] as const;
const JORNADAS = ["tiempo_completo", "medio_tiempo", "por_horas"] as const;
const MODALIDADES = ["presencial", "hibrido", "remoto"] as const;

export type TipoContrato = (typeof TIPOS_CONTRATO)[number];
export type Jornada = (typeof JORNADAS)[number];
export type Modalidad = (typeof MODALIDADES)[number];

export const esquemaVacante = z.object({
  cargo: z.string().trim().min(3, "Escriba el cargo.").max(150),
  descripcion: z
    .string()
    .trim()
    .min(10, "La descripción debe tener al menos 10 caracteres.")
    .max(5000),
  formacion_requerida: z.string().trim().max(2000).optional(),
  experiencia_requerida: z.string().trim().max(2000).optional(),
  requisitos: z
    .array(
      z.object({
        habilidad: z.string().trim().min(1).max(100),
        nivel: z.string().max(30).optional(),
      }),
    )
    .max(50, "Máximo 50 requisitos."),
  salario: z.string().trim().max(100, "Máximo 100 caracteres.").optional(),
  tipo_contrato: z.enum(TIPOS_CONTRATO).optional(),
  jornada: z.enum(JORNADAS).optional(),
  modalidad: z.enum(MODALIDADES).optional(),
});

export const esquemaUsuarioInterno = z.object({
  nombre: z.string().trim().min(2, "Escriba el nombre.").max(150),
  correo,
  contrasena: contrasenaNueva,
  rol: z.enum(["administrador", "reclutador"], { error: "Seleccione un rol." }),
});

/** Datos del encuentro que recibe por correo el candidato seleccionado. */
export const esquemaEncuentro = z
  .object({
    direccion: z
      .string()
      .trim()
      .min(5, "Escriba la dirección del encuentro.")
      .max(200, "Máximo 200 caracteres.")
      .regex(/^[^\r\n<>]+$/, "La dirección no puede contener los signos < o >."),
    fecha: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Elija la fecha."),
    hora: z.string().regex(/^\d{2}:\d{2}/, "Elija la hora."),
    telefono: z
      .string()
      .trim()
      .regex(/^\+?[0-9][0-9 ()-]{6,19}$/, "Escriba un teléfono válido."),
  })
  .refine((e) => Date.parse(`${e.fecha}T${e.hora.slice(0, 5)}:00-05:00`) > Date.now(), {
    message: "La fecha y la hora del encuentro deben ser futuras.",
    path: ["fecha"],
  });

/** Errores de validación por campo, listos para mostrar junto a cada campo. */
export function erroresPorCampo(error: z.ZodError): Record<string, string> {
  const errores: Record<string, string> = {};
  for (const problema of error.issues) {
    const campo = String(problema.path[0] ?? "formulario");
    errores[campo] ??= problema.message;
  }
  return errores;
}

// --- Tipos de las respuestas de la API ---

/** Resumen de la oferta; las vacantes antiguas pueden no tenerlo. */
export type ResumenOferta = {
  salario: string | null;
  tipo_contrato: TipoContrato | null;
  jornada: Jornada | null;
  modalidad: Modalidad | null;
};

/** Vacante que se muestra sin sesión en la página de inicio. */
export type VacanteDestacada = ResumenOferta & {
  id: number;
  cargo: string;
  descripcion: string;
  /** Textos en cada idioma; null si todavía no se han traducido. */
  traducciones?: PorIdioma<{ cargo: string; descripcion: string; salario: string | null }> | null;
};

type PorIdioma<T> = Partial<Record<"es" | "en", T>>;

type TextosVacante = {
  cargo: string;
  descripcion: string;
  formacion_requerida: string | null;
  experiencia_requerida: string | null;
  salario: string | null;
  requisitos: { habilidad: string; nivel: string | null }[];
};

export type Vacante = ResumenOferta & {
  id: number;
  cargo: string;
  descripcion: string;
  formacion_requerida: string | null;
  experiencia_requerida: string | null;
  estado: "borrador" | "publicada" | "cerrada";
  fecha_creacion: string;
  requisitos: { habilidad: string; nivel: string | null }[];
  traducciones?: PorIdioma<TextosVacante> | null;
  /** Solo en el listado del candidato: se parece a su perfil. */
  recomendada?: boolean;
};

export type Perfil = {
  telefono: string | null;
  formacion: string | null;
  experiencia: string | null;
  certificaciones: string | null;
  habilidades: string[];
  requiere_revision: boolean;
  tiene_hoja_de_vida: boolean;
  fecha_carga_hoja_de_vida: string | null;
};

export type EstadoPostulacion = "recibida" | "en_revision" | "seleccionada" | "no_seleccionada";

/** Citación del candidato seleccionado: la misma que recibió por correo. */
export type Citacion = {
  direccion: string;
  /** AAAA-MM-DD, hora de Colombia. */
  fecha: string;
  /** HH:MM:SS, hora de Colombia. */
  hora: string;
  telefono: string;
};

export type PostulacionCandidato = {
  id: number;
  vacante_id: number;
  cargo: string;
  cargo_traducido?: PorIdioma<string> | null;
  estado: EstadoPostulacion;
  fecha: string;
  /** El reclutador cambió el estado y el candidato todavía no lo ha visto. */
  novedad?: boolean;
  fecha_cambio_estado?: string | null;
  /** Solo si fue seleccionada. */
  citacion?: Citacion | null;
};

export type PostulacionReclutador = {
  id: number;
  vacante_id: number;
  candidato_id: number;
  nombre_candidato: string;
  estado: EstadoPostulacion;
  fecha: string;
  requiere_revision: boolean;
  estado_analisis: "pendiente" | "en_procesamiento" | "completado" | "error" | null;
  nivel_coincidencia: "alto" | "medio" | "bajo" | null;
  cargo: string;
  cargo_traducido?: PorIdioma<string> | null;
  habilidades_detectadas: string[];
  habilidades_detectadas_en: string[];
};

export type Analisis = {
  estado: "pendiente" | "en_procesamiento" | "completado" | "error";
  fecha_actualizacion: string;
  resumen: string | null;
  habilidades_detectadas: string[];
  nivel_coincidencia: "alto" | "medio" | "bajo" | null;
  explicacion: string | null;
  /** Versión en inglés; los análisis anteriores no la tienen hasta que se pide. */
  traduccion_en?: {
    resumen: string;
    habilidades_detectadas: string[];
    explicacion: string;
  } | null;
  reintentable: boolean;
};

export type DetallePostulacion = {
  id: number;
  vacante_id: number;
  cargo: string;
  cargo_traducido?: PorIdioma<string> | null;
  estado: EstadoPostulacion;
  fecha: string;
  candidato_id: number;
  nombre_candidato: string;
  correo_candidato: string;
  telefono: string | null;
  formacion: string | null;
  experiencia: string | null;
  certificaciones: string | null;
  habilidades: string[];
  requiere_revision: boolean;
  analisis: Analisis | null;
};

export type UsuarioAdministrado = {
  id: number;
  nombre: string;
  correo: string;
  rol: "administrador" | "reclutador" | "candidato";
  estado: "pendiente_verificacion" | "activo" | "inactivo";
  correo_verificado: boolean;
};

export type RegistroAuditoria = {
  id: number;
  usuario_id: number | null;
  operacion: string;
  fecha: string;
  elemento_afectado: string;
};

export const ETIQUETAS_ESTADO_POSTULACION: Record<EstadoPostulacion, string> = {
  recibida: "Recibida",
  en_revision: "En revisión",
  seleccionada: "Seleccionada",
  no_seleccionada: "No seleccionada",
};

export const ETIQUETAS_ESTADO_VACANTE: Record<Vacante["estado"], string> = {
  borrador: "Borrador",
  publicada: "Publicada",
  cerrada: "Cerrada",
};

export const ETIQUETAS_TIPO_CONTRATO: Record<TipoContrato, string> = {
  termino_indefinido: "Término indefinido",
  termino_fijo: "Término fijo",
  obra_o_labor: "Obra o labor",
  prestacion_de_servicios: "Prestación de servicios",
  aprendizaje: "Aprendizaje",
};

export const ETIQUETAS_JORNADA: Record<Jornada, string> = {
  tiempo_completo: "Tiempo completo",
  medio_tiempo: "Medio tiempo",
  por_horas: "Por horas",
};

export const ETIQUETAS_MODALIDAD: Record<Modalidad, string> = {
  presencial: "Presencial",
  hibrido: "Híbrido",
  remoto: "Remoto",
};
