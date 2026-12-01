/**
 * Rutas por rol (T19). Las usan `proxy.ts` y la interfaz.
 *
 * El proxy solo orienta la navegación: la autorización real la hace la API en cada
 * endpoint (rol y propietario del recurso).
 */

export type Rol = "candidato" | "reclutador" | "administrador";

export const INICIO_POR_ROL: Record<Rol, string> = {
  candidato: "/vacantes",
  reclutador: "/reclutador",
  administrador: "/admin/usuarios",
};

/** Prefijos de ruta que solo puede abrir cada rol. */
export const RUTAS_POR_ROL: Record<Rol, string[]> = {
  candidato: ["/vacantes", "/perfil", "/postulaciones"],
  reclutador: ["/reclutador"],
  administrador: ["/admin"],
};

/** Pantallas de acceso: con sesión iniciada se redirige al inicio del rol. */
export const RUTAS_DE_ACCESO = ["/login", "/registro"];

export function esRol(valor: string | undefined): valor is Rol {
  return valor === "candidato" || valor === "reclutador" || valor === "administrador";
}

function coincide(ruta: string, prefijo: string): boolean {
  return ruta === prefijo || ruta.startsWith(`${prefijo}/`);
}

/** Rol al que pertenece una ruta protegida, o null si es pública. */
export function rolDeRuta(ruta: string): Rol | null {
  for (const rol of Object.keys(RUTAS_POR_ROL) as Rol[]) {
    if (RUTAS_POR_ROL[rol].some((prefijo) => coincide(ruta, prefijo))) {
      return rol;
    }
  }
  return null;
}

export function esRutaDeAcceso(ruta: string): boolean {
  return RUTAS_DE_ACCESO.some((prefijo) => coincide(ruta, prefijo));
}

/** Evita redirecciones abiertas: solo se aceptan rutas internas. */
export function rutaInternaSegura(valor: string | null | undefined): string | null {
  if (!valor || !valor.startsWith("/") || valor.startsWith("//") || valor.includes("\\")) {
    return null;
  }
  return valor;
}
