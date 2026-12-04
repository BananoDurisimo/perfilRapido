/**
 * Flujos críticos de extremo a extremo (T26, Constitución 3): registro, inicio de
 * sesión, carga de hoja de vida, postulación y análisis, con la API real, PostgreSQL,
 * Claude simulado y correo simulado.
 *
 * Una sola prueba en serie: cada paso depende del anterior. Cada rol usa su propio
 * contexto de navegador (sus propias cookies).
 */

import { expect, test, type Browser } from "@playwright/test";

import {
  correosEnviados,
  correoUnico,
  crearPdf,
  enlaceDeVerificacion,
  iniciarSesion,
} from "./utilidades";

const ADMIN_CORREO = process.env.E2E_ADMIN_CORREO ?? "admin@ejemplo.test";
const ADMIN_CONTRASENA = process.env.E2E_ADMIN_CONTRASENA ?? "clave-admin-e2e";
const CONTRASENA = "clave-segura-e2e-123";

async function nuevaPagina(browser: Browser) {
  const contexto = await browser.newContext();
  return contexto.newPage();
}

test("registro, hoja de vida, postulación, análisis y revisión", async ({ browser }) => {
  const correoReclutador = correoUnico("reclutador");
  const correoCandidato = correoUnico("candidata");
  const cargo = `Analista de datos E2E ${Date.now()}`;

  // 1. El administrador crea un reclutador.
  const admin = await nuevaPagina(browser);
  await iniciarSesion(admin, ADMIN_CORREO, ADMIN_CONTRASENA);
  await expect(admin).toHaveURL(/\/admin\/usuarios$/);
  const nuevo = admin.locator("section", { hasText: "Nuevo usuario interno" });
  await nuevo.getByLabel("Nombre").fill("Rita Reclutadora");
  await nuevo.getByLabel("Correo").fill(correoReclutador);
  await nuevo.getByLabel("Contraseña inicial").fill(CONTRASENA);
  await nuevo.getByLabel("Rol").selectOption("reclutador");
  await nuevo.getByRole("button", { name: "Crear usuario" }).click();
  await expect(admin.getByText("Se creó la cuenta de Rita Reclutadora.")).toBeVisible();

  // 2. El reclutador crea y publica una vacante.
  const reclutador = await nuevaPagina(browser);
  await iniciarSesion(reclutador, correoReclutador, CONTRASENA);
  await expect(reclutador).toHaveURL(/\/reclutador$/);
  await reclutador.goto("/reclutador/vacantes/nueva");
  await reclutador.getByLabel("Cargo").fill(cargo);
  await reclutador.getByLabel("Descripción").fill("Análisis de información comercial y tableros.");
  await reclutador.getByLabel("Habilidad 1", { exact: true }).fill("SQL");
  await reclutador.getByRole("button", { name: "Agregar habilidad" }).click();
  await reclutador.getByLabel("Habilidad 2", { exact: true }).fill("Python");
  await reclutador.getByRole("button", { name: "Crear vacante (borrador)" }).click();
  await expect(reclutador.getByRole("heading", { name: cargo })).toBeVisible();
  await reclutador.getByRole("button", { name: "Publicar" }).click();
  await expect(reclutador.getByText("Estado: Publicada")).toBeVisible();

  // 3. La candidata se registra y verifica su correo (Brevo simulado).
  const candidata = await nuevaPagina(browser);
  await candidata.goto("/registro");
  await candidata.getByLabel("Nombre completo").fill("Ana Prueba");
  await candidata.getByLabel("Correo electrónico").fill(correoCandidato);
  await candidata.getByLabel("Contraseña", { exact: true }).fill(CONTRASENA);
  await candidata.getByLabel("Confirmar contraseña").fill(CONTRASENA);
  await candidata.getByLabel(/Autorizo el tratamiento/).check();
  await candidata.getByRole("button", { name: "Crear cuenta" }).click();
  await expect(candidata.getByRole("heading", { name: "Revise su correo" })).toBeVisible();

  // Sin verificar no puede ingresar (CP-03).
  await iniciarSesion(candidata, correoCandidato, CONTRASENA);
  // Next.js agrega su propio role="alert" (anunciador de rutas): se filtra por texto.
  await expect(
    candidata.getByRole("alert").filter({ hasText: "verificar su correo" }),
  ).toBeVisible();

  const enlace = new URL(await enlaceDeVerificacion(correoCandidato));
  await candidata.goto(enlace.pathname + enlace.search);
  await expect(candidata.getByRole("heading", { name: "Correo verificado" })).toBeVisible();

  // 4. Inicia sesión, carga su hoja de vida y se postula.
  // Lo primero que ve es la página para cargarla.
  await iniciarSesion(candidata, correoCandidato, CONTRASENA);
  await expect(candidata).toHaveURL(/\/perfil$/);
  await expect(
    candidata.getByRole("heading", { name: "Empecemos por su hoja de vida" }),
  ).toBeVisible();

  // Con la sesión abierta, la página de inicio no ofrece ingresar ni registrarse.
  await candidata.goto("/");
  await expect(candidata.getByRole("link", { name: "Ir a mi panel" })).toBeVisible();
  await expect(candidata.getByRole("link", { name: "Iniciar sesión" })).toHaveCount(0);
  await candidata.goto("/perfil");
  await candidata.getByLabel("Seleccionar archivo").setInputFiles({
    name: "hoja-de-vida.pdf",
    mimeType: "application/pdf",
    buffer: crearPdf([
      "Ana Prueba",
      "Estado civil: casada",
      "Experiencia",
      "Analista de datos en Banco Ficticio (2018-2023)",
      "Habilidades",
      "SQL, Python, Excel",
    ]),
  });
  await candidata.getByRole("button", { name: "Cargar hoja de vida" }).click();
  await expect(candidata.getByText("Procesamos su hoja de vida.")).toBeVisible();
  await expect(candidata.getByLabel("Habilidades")).toHaveValue("sql, python, excel");
  await expect(candidata.getByLabel("Experiencia")).not.toHaveValue(/casada/);

  await candidata.goto("/vacantes");
  // Con hoja de vida se ven solo las vacantes relacionadas, y la búsqueda filtra al escribir.
  await expect(
    candidata.getByRole("button", { name: /^Relacionadas con mi hoja de vida/ }),
  ).toHaveAttribute("aria-pressed", "true");
  await candidata.getByLabel("Buscar por palabra clave").fill(cargo.toLowerCase());
  await expect(candidata.getByRole("link", { name: cargo })).toBeVisible();
  await candidata.getByRole("link", { name: cargo }).click();
  // La lista ya muestra la primera vacante a la derecha: se espera a la elegida.
  await expect(candidata).toHaveURL(/\/vacantes\/\d+$/);
  await candidata.getByRole("button", { name: "Postularme" }).click();
  await expect(candidata.getByText("Te postulaste a esta vacante.")).toBeVisible();

  // Al volver ya no se ofrece postularse otra vez: se muestra el estado (CP-09; la API
  // también rechaza la segunda postulación, lo cubren las pruebas del backend).
  await candidata.reload();
  await expect(candidata.getByRole("status").filter({ hasText: "Ya te postulaste" })).toBeVisible();
  await expect(candidata.getByRole("button", { name: "Postularme" })).toHaveCount(0);

  // La candidata ve su postulación sin análisis (RF-12) y no entra al panel del reclutador.
  await candidata.goto("/postulaciones");
  const fila = candidata.getByRole("row", { name: new RegExp(cargo) });
  await expect(fila).toContainText("Recibida");
  await expect(candidata.getByText(/coincidencia/i)).toHaveCount(0);
  await candidata.goto("/reclutador");
  await expect(candidata).toHaveURL(/\/vacantes$/);

  // 5. El reclutador revisa el análisis (Claude simulado) y cambia el estado a mano.
  await reclutador.goto("/reclutador/vacantes");
  await reclutador
    .getByRole("listitem")
    .filter({ hasText: cargo })
    .getByRole("link", { name: "Ver postulaciones" })
    .click();
  await reclutador.getByRole("link", { name: "Ver revisión de Ana Prueba" }).click();
  // Next.js conserva oculta la lista anterior, que también muestra el nivel.
  await expect(reclutador.getByText("Coincidencia alta").filter({ visible: true })).toBeVisible({
    timeout: 30_000,
  });
  await expect(reclutador.getByText(/Cumple 2 de 2 habilidades requeridas/)).toBeVisible();
  await reclutador.getByLabel("Estado de la postulación").selectOption("en_revision");
  await reclutador.getByRole("button", { name: "Guardar estado" }).click();
  await expect(reclutador.getByText("Estado actualizado.")).toBeVisible();

  // La candidata ve el aviso en el menú y el nuevo estado.
  await candidata.goto("/vacantes");
  await expect(candidata.getByText("1 postulación cambió de estado")).toBeAttached();
  await candidata.goto("/postulaciones");
  await expect(candidata.getByText("Cambio reciente")).toBeVisible();
  await expect(candidata.getByText("1 postulación cambió de estado")).toHaveCount(0);
  await expect(candidata.getByRole("row", { name: new RegExp(cargo) })).toContainText(
    "En revisión",
  );

  // Al seleccionarla se piden los datos del encuentro y la candidata recibe el correo.
  await reclutador.getByLabel("Estado de la postulación").selectOption("seleccionada");
  await reclutador.getByRole("button", { name: "Guardar estado" }).click();
  const dialogo = reclutador.getByRole("dialog", { name: "Seleccionar a Ana Prueba" });
  await dialogo.getByLabel("Dirección del encuentro").fill("Calle 10 # 5-20, oficina 301");
  await dialogo.getByLabel("Fecha").fill("2099-12-10");
  await dialogo.getByLabel("Hora").fill("14:30");
  await dialogo.getByLabel("Teléfono de contacto").fill("3001112233");
  await dialogo.getByRole("button", { name: "Guardar y enviar correo" }).click();
  await expect(reclutador.getByText("Enviamos el correo al candidato.")).toBeVisible();
  expect(await correosEnviados("seleccionado", correoCandidato)).toEqual([
    expect.objectContaining({
      cargo,
      direccion: "Calle 10 # 5-20, oficina 301",
      fecha: "2099-12-10",
      hora: "14:30",
      telefono: "3001112233",
    }),
  ]);

  // 6. El administrador ve la consulta del perfil en la auditoría (CP-14).
  await admin.goto("/admin/auditoria");
  await admin.getByLabel("Operación").selectOption("consulta");
  await admin.getByRole("button", { name: "Filtrar" }).click();
  await expect(admin.getByRole("cell", { name: /^candidato:\d+$/ }).first()).toBeVisible();
});

test("las cookies de sesión no son accesibles desde JavaScript", async ({ page, context }) => {
  await iniciarSesion(page, ADMIN_CORREO, ADMIN_CONTRASENA);
  await expect(page).toHaveURL(/\/admin\/usuarios$/);

  const cookies = await context.cookies();
  const sesion = cookies.filter((c) => c.name.startsWith("pr_"));
  expect(sesion.map((c) => c.name).sort()).toEqual(["pr_acceso", "pr_renovacion", "pr_rol"]);
  for (const cookie of sesion) {
    expect(cookie.httpOnly).toBe(true);
    expect(cookie.secure).toBe(true);
    expect(cookie.sameSite).toBe("Strict");
  }
  expect(await page.evaluate(() => document.cookie)).not.toContain("pr_acceso");
});

test("al volver atrás después de ingresar, el botón no queda en «Ingresando…»", async ({
  page,
}) => {
  await iniciarSesion(page, ADMIN_CORREO, ADMIN_CONTRASENA);
  await expect(page).toHaveURL(/\/admin\/usuarios$/);

  // Next.js conserva la pantalla de acceso; al volver, el formulario debe estar listo.
  await page.goBack();
  await page.waitForLoadState();
  if (new URL(page.url()).pathname === "/login") {
    await expect(page.getByRole("button", { name: "Ingresar", exact: true })).toBeEnabled();
  }
  await expect(page.getByText("Ingresando…")).toHaveCount(0);
});
