/**
 * Configuración de Playwright para las pruebas de extremo a extremo (T26).
 *
 * Levanta la API (FastAPI) con Claude y Brevo simulados y el frontend en modo de
 * producción. Requiere PostgreSQL con las migraciones aplicadas y un administrador
 * inicial (ver el trabajo "E2E" de `.github/workflows/ci.yml`):
 *
 *   DATABASE_URL=... E2E_ADMIN_CORREO=... E2E_ADMIN_CONTRASENA=... npm run test:e2e
 */

import os from "node:os";
import path from "node:path";

import { defineConfig, devices } from "@playwright/test";

/** Archivo donde la API simulada escribe los correos (enlaces de verificación). */
export const ARCHIVO_CORREOS =
  process.env.E2E_ARCHIVO_CORREOS ?? path.join(os.tmpdir(), "perfilrapido-correos.jsonl");
process.env.E2E_ARCHIVO_CORREOS = ARCHIVO_CORREOS;

const PUERTO_API = 8000;
const PUERTO_WEB = 3000;

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  timeout: 120_000,
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  use: {
    // localhost: el navegador acepta las cookies Secure sin HTTPS.
    baseURL: `http://localhost:${PUERTO_WEB}`,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: `python -m uvicorn app.main:app --host 127.0.0.1 --port ${PUERTO_API}`,
      cwd: path.join(__dirname, "..", "backend"),
      url: `http://127.0.0.1:${PUERTO_API}/openapi.json`,
      reuseExistingServer: !process.env.CI,
      timeout: 60_000,
      env: {
        DATABASE_URL: process.env.DATABASE_URL ?? "",
        PROVEEDOR_IA: "simulado",
        CORREO_SIMULADO_ARCHIVO: ARCHIVO_CORREOS,
        FRONTEND_URL: `http://localhost:${PUERTO_WEB}`,
        JWT_SECRET_KEY: process.env.JWT_SECRET_KEY ?? "clave-solo-para-pruebas-e2e-de-perfilrapido",
      },
    },
    {
      command: `npm run start -- --port ${PUERTO_WEB}`,
      url: `http://localhost:${PUERTO_WEB}`,
      reuseExistingServer: !process.env.CI,
      timeout: 60_000,
      env: { API_BASE_URL: `http://127.0.0.1:${PUERTO_API}` },
    },
  ],
});
