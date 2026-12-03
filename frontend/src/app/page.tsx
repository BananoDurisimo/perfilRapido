import { cookies } from "next/headers";

import { PaginaInicio } from "@/components/PaginaInicio";
import { esRol, type Rol } from "@/lib/rutas";
import { COOKIE_RENOVACION, COOKIE_ROL } from "@/lib/sesion";

/** Rol de la sesión abierta, o null. Solo orienta la interfaz: la API valida los permisos. */
async function rolDeSesion(): Promise<Rol | null> {
  const galletas = await cookies();
  const rol = galletas.get(COOKIE_ROL)?.value;
  return galletas.has(COOKIE_RENOVACION) && esRol(rol) ? rol : null;
}

export default function HomePage() {
  // Sin await: la página se muestra de inmediato y solo los accesos esperan a la sesión.
  return <PaginaInicio sesion={rolDeSesion()} />;
}
