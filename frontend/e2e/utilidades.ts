/** Utilidades de las pruebas de extremo a extremo (T26). Solo datos ficticios. */

import { readFile } from "node:fs/promises";

import { expect, type Page } from "@playwright/test";

/** PDF mínimo con una línea de texto por elemento (fuente estándar Helvetica). */
export function crearPdf(lineas: string[]): Buffer {
  const escapar = (t: string) => t.replace(/[\\()]/g, (c) => `\\${c}`);
  const flujo = lineas
    .map((linea, i) => `BT 0 g /F1 11 Tf 50 ${780 - i * 16} Td (${escapar(linea)}) Tj ET`)
    .join("\n");
  const objetos = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
    `<< /Length ${Buffer.byteLength(flujo, "latin1")} >>\nstream\n${flujo}\nendstream`,
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
  ];
  let salida = "%PDF-1.4\n";
  const posiciones: number[] = [];
  objetos.forEach((objeto, i) => {
    posiciones.push(Buffer.byteLength(salida, "latin1"));
    salida += `${i + 1} 0 obj\n${objeto}\nendobj\n`;
  });
  const inicioXref = Buffer.byteLength(salida, "latin1");
  salida += `xref\n0 ${objetos.length + 1}\n0000000000 65535 f \n`;
  for (const posicion of posiciones) {
    salida += `${String(posicion).padStart(10, "0")} 00000 n \n`;
  }
  salida += `trailer\n<< /Size ${objetos.length + 1} /Root 1 0 R >>\nstartxref\n${inicioXref}\n%%EOF\n`;
  return Buffer.from(salida, "latin1");
}

type CorreoSimulado = { tipo: string; correo: string; enlace: string };

/** Correos de un tipo que la API simulada envió a un destinatario. */
export async function correosEnviados(tipo: string, correo: string): Promise<CorreoSimulado[]> {
  const archivo = process.env.E2E_ARCHIVO_CORREOS!;
  const contenido = await readFile(archivo, "utf-8").catch(() => "");
  return contenido
    .split("\n")
    .filter(Boolean)
    .map((linea) => JSON.parse(linea) as CorreoSimulado)
    .filter((c) => c.tipo === tipo && c.correo === correo);
}

/** Espera el último enlace de verificación enviado (por la API simulada) a un correo. */
export async function enlaceDeVerificacion(correo: string): Promise<string> {
  let enlace: string | undefined;
  await expect
    .poll(
      async () => {
        enlace = (await correosEnviados("verificacion", correo)).at(-1)?.enlace;
        return enlace;
      },
      { message: `No llegó el correo de verificación a ${correo}`, timeout: 15_000 },
    )
    .toBeTruthy();
  return enlace!;
}

export async function iniciarSesion(page: Page, correo: string, contrasena: string) {
  await page.goto("/login");
  await page.getByLabel("Correo electrónico").fill(correo);
  await page.getByLabel("Contraseña").fill(contrasena);
  await page.getByRole("button", { name: "Ingresar", exact: true }).click();
}

export function correoUnico(prefijo: string): string {
  return `${prefijo}-${Date.now()}-${Math.floor(Math.random() * 1e6)}@ejemplo.test`;
}
