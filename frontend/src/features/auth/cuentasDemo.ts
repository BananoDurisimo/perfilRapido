/**
 * Cuentas de demostración que crea el backend con DATOS_DEMO_CONTRASENA
 * (backend/app/interfaces/cli/datos_demo.py). Son perfiles ficticios: el acceso rápido
 * del inicio de sesión las usa para recorrer el aplicativo. No incluye al administrador.
 *
 * Para ocultar el acceso rápido, defina NEXT_PUBLIC_ACCESO_DEMO=false al compilar.
 */

export const ACCESO_DEMO_ACTIVO = process.env.NEXT_PUBLIC_ACCESO_DEMO !== "false";

export const CONTRASENA_DEMO = "1234567890";

const DOMINIO = "demo.perfilrapido.test";

export type CuentaDemo = { nombre: string; correo: string; detalle: string };

export const RECLUTADORES_DEMO: CuentaDemo[] = [
  { nombre: "Laura Gómez", correo: `laura.gomez@${DOMINIO}`, detalle: "8 vacantes" },
  { nombre: "Andrés Pérez", correo: `andres.perez@${DOMINIO}`, detalle: "7 vacantes" },
];

export const CANDIDATOS_DEMO: CuentaDemo[] = [
  { nombre: "Valentina Ríos", correo: `valentina.rios@${DOMINIO}`, detalle: "Analista de datos" },
  {
    nombre: "Santiago Morales",
    correo: `santiago.morales@${DOMINIO}`,
    detalle: "Backend Python",
  },
  { nombre: "Camila Herrera", correo: `camila.herrera@${DOMINIO}`, detalle: "Diseño UX/UI" },
  {
    nombre: "Juan Pablo Castro",
    correo: `juanpablo.castro@${DOMINIO}`,
    detalle: "Contabilidad",
  },
  { nombre: "Daniela Vargas", correo: `daniela.vargas@${DOMINIO}`, detalle: "Frontend React" },
  { nombre: "Mateo Jiménez", correo: `mateo.jimenez@${DOMINIO}`, detalle: "Administrativo" },
];
