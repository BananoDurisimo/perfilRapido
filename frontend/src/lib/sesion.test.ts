// @vitest-environment node
/** Pruebas de la sesión segura, el puente a la API y la protección de rutas (T19). */

import { NextRequest } from "next/server";
import { afterEach, describe, expect, it, vi } from "vitest";

import { POST as login } from "@/app/api/auth/login/route";
import { GET as backendGet, POST as backendPost } from "@/app/api/backend/[...ruta]/route";
import { proxy } from "@/proxy";
import { rolDeRuta, rutaInternaSegura } from "@/lib/rutas";

const ORIGEN = "http://localhost:3000";

function peticion(
  ruta: string,
  init: { method?: string; body?: string; cookies?: Record<string, string>; origin?: string } = {},
) {
  const cabeceras = new Headers({ "content-type": "application/json" });
  if (init.cookies) {
    cabeceras.set(
      "cookie",
      Object.entries(init.cookies)
        .map(([k, v]) => `${k}=${v}`)
        .join("; "),
    );
  }
  if (init.origin) cabeceras.set("origin", init.origin);
  return new NextRequest(`${ORIGEN}${ruta}`, {
    method: init.method ?? "GET",
    body: init.body,
    headers: cabeceras,
  });
}

function contexto(ruta: string[]) {
  return { params: Promise.resolve({ ruta }) };
}

const SESION_API = {
  token_acceso: "jwt-de-acceso",
  token_renovacion: "token-de-renovacion",
  tipo_token: "bearer",
  expira_en: 900,
  rol: "candidato",
  nombre: "Ana Prueba",
};

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("inicio de sesión", () => {
  it("guarda los tokens en cookies httpOnly y no los devuelve al navegador", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(SESION_API)));

    const respuesta = await login(
      peticion("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ correo: "ana@ejemplo.test", contrasena: "x" }),
      }),
    );

    const cuerpo = await respuesta.json();
    expect(cuerpo).toEqual({ rol: "candidato", nombre: "Ana Prueba" });
    expect(JSON.stringify(cuerpo)).not.toContain("jwt-de-acceso");
    const cookies = respuesta.headers.getSetCookie();
    expect(cookies).toHaveLength(3);
    for (const cookie of cookies) {
      expect(cookie).toMatch(/HttpOnly/i);
      expect(cookie).toMatch(/Secure/i);
      expect(cookie).toMatch(/SameSite=strict/i);
    }
    expect(cookies.find((c) => c.startsWith("pr_acceso="))).toContain("jwt-de-acceso");
  });

  it("propaga el error de credenciales sin crear cookies", async () => {
    const error = { error: { codigo: "CREDENCIALES_INVALIDAS", mensaje: "No válido" } };
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(error, { status: 401 })));

    const respuesta = await login(
      peticion("/api/auth/login", { method: "POST", body: JSON.stringify({}) }),
    );

    expect(respuesta.status).toBe(401);
    expect(respuesta.headers.getSetCookie()).toHaveLength(0);
  });

  it("rechaza peticiones de otro origen (CSRF)", async () => {
    const fetchSimulado = vi.fn();
    vi.stubGlobal("fetch", fetchSimulado);

    const respuesta = await login(
      peticion("/api/auth/login", { method: "POST", body: "{}", origin: "https://malicioso.test" }),
    );

    expect(respuesta.status).toBe(403);
    expect(fetchSimulado).not.toHaveBeenCalled();
  });
});

describe("puente a la API", () => {
  it("agrega el token de la cookie y reenvía la petición", async () => {
    const fetchSimulado = vi.fn().mockResolvedValue(Response.json([{ id: 1 }]));
    vi.stubGlobal("fetch", fetchSimulado);

    const respuesta = await backendGet(
      peticion("/api/backend/vacantes?q=datos", { cookies: { pr_acceso: "jwt-de-acceso" } }),
      contexto(["vacantes"]),
    );

    expect(await respuesta.json()).toEqual([{ id: 1 }]);
    const [url, init] = fetchSimulado.mock.calls[0];
    expect(url).toBe("http://localhost:8000/vacantes?q=datos");
    expect(new Headers(init.headers).get("Authorization")).toBe("Bearer jwt-de-acceso");
  });

  it("no permite usar las rutas que devuelven tokens", async () => {
    const fetchSimulado = vi.fn();
    vi.stubGlobal("fetch", fetchSimulado);

    for (const ruta of [
      ["auth", "login"],
      ["auth", "renovar"],
    ]) {
      const respuesta = await backendPost(
        peticion(`/api/backend/${ruta.join("/")}`, { method: "POST", body: "{}" }),
        contexto(ruta),
      );
      expect(respuesta.status).toBe(404);
    }
    expect(fetchSimulado).not.toHaveBeenCalled();
  });

  it("renueva la sesión una vez si el token venció y reintenta", async () => {
    const fetchSimulado = vi
      .fn()
      .mockResolvedValueOnce(
        Response.json({ error: { codigo: "NO_AUTENTICADO" } }, { status: 401 }),
      )
      .mockResolvedValueOnce(Response.json({ ...SESION_API, token_acceso: "jwt-nuevo" }))
      .mockResolvedValueOnce(Response.json({ ok: true }));
    vi.stubGlobal("fetch", fetchSimulado);

    const respuesta = await backendGet(
      peticion("/api/backend/candidato/perfil", {
        cookies: { pr_acceso: "jwt-vencido", pr_renovacion: "token-de-renovacion" },
      }),
      contexto(["candidato", "perfil"]),
    );

    expect(respuesta.status).toBe(200);
    expect(fetchSimulado.mock.calls[1][0]).toBe("http://localhost:8000/auth/renovar");
    const reintento = new Headers(fetchSimulado.mock.calls[2][1].headers);
    expect(reintento.get("Authorization")).toBe("Bearer jwt-nuevo");
    expect(respuesta.headers.getSetCookie().some((c) => c.includes("jwt-nuevo"))).toBe(true);
  });

  it("borra la sesión si la renovación falla", async () => {
    const noAutenticado = () => Response.json({ error: { codigo: "X" } }, { status: 401 });
    vi.stubGlobal(
      "fetch",
      vi.fn().mockImplementation(async () => noAutenticado()),
    );

    const respuesta = await backendGet(
      peticion("/api/backend/candidato/perfil", {
        cookies: { pr_acceso: "jwt-vencido", pr_renovacion: "revocado" },
      }),
      contexto(["candidato", "perfil"]),
    );

    expect(respuesta.status).toBe(401);
    expect(respuesta.headers.getSetCookie().every((c) => /Max-Age=0/i.test(c))).toBe(true);
  });

  it("dos peticiones a la vez con el acceso vencido renuevan una sola vez", async () => {
    const fetchSimulado = vi
      .fn()
      .mockImplementation(async (url: string) =>
        url.endsWith("/auth/renovar")
          ? Response.json({ ...SESION_API, token_acceso: "jwt-compartido" })
          : Response.json({ ok: true }),
      );
    vi.stubGlobal("fetch", fetchSimulado);
    const pedir = () =>
      backendGet(
        peticion("/api/backend/reclutador/resumen", {
          cookies: { pr_renovacion: "token-concurrente" },
        }),
        contexto(["reclutador", "resumen"]),
      );

    const respuestas = await Promise.all([pedir(), pedir()]);

    expect(respuestas.map((r) => r.status)).toEqual([200, 200]);
    const renovaciones = fetchSimulado.mock.calls.filter(([url]) => url.endsWith("/auth/renovar"));
    expect(renovaciones).toHaveLength(1);
  });

  it("rechaza cuerpos de más de 6 MB sin llamar a la API", async () => {
    const fetchSimulado = vi.fn();
    vi.stubGlobal("fetch", fetchSimulado);

    const respuesta = await backendPost(
      peticion("/api/backend/candidato/perfil", {
        method: "POST",
        body: "x".repeat(6 * 1024 * 1024 + 1),
        cookies: { pr_acceso: "jwt" },
      }),
      contexto(["candidato", "perfil"]),
    );

    expect(respuesta.status).toBe(413);
    expect(fetchSimulado).not.toHaveBeenCalled();
  });

  it("envía la IP del navegador con la clave del proxy", async () => {
    vi.stubEnv("CLAVE_PROXY", "clave-compartida");
    const fetchSimulado = vi.fn().mockResolvedValue(Response.json({ ok: true }));
    vi.stubGlobal("fetch", fetchSimulado);
    const solicitud = peticion("/api/backend/auth/registro", { method: "POST", body: "{}" });
    solicitud.headers.set("x-forwarded-for", "181.1.2.3, 10.0.0.1");

    await backendPost(solicitud, contexto(["auth", "registro"]));

    const enviadas = new Headers(fetchSimulado.mock.calls[0][1].headers);
    expect(enviadas.get("X-Cliente-IP")).toBe("181.1.2.3");
    expect(enviadas.get("X-Clave-Proxy")).toBe("clave-compartida");
    vi.unstubAllEnvs();
  });
});

describe("protección de rutas por rol", () => {
  const sesion = (rol: string) => ({ pr_rol: rol, pr_renovacion: "token" });

  it.each([
    ["/perfil", "reclutador", "/reclutador"],
    ["/reclutador/vacantes", "candidato", "/vacantes"],
    ["/admin/usuarios", "reclutador", "/reclutador"],
    ["/login", "administrador", "/admin/usuarios"],
  ])("%s con rol %s redirige a %s", (ruta, rol, destino) => {
    const respuesta = proxy(peticion(ruta, { cookies: sesion(rol) }));

    expect(new URL(respuesta.headers.get("location")!).pathname).toBe(destino);
  });

  it("deja pasar a cada rol a sus rutas", () => {
    const respuesta = proxy(peticion("/reclutador/vacantes", { cookies: sesion("reclutador") }));

    expect(respuesta.headers.get("location")).toBeNull();
  });

  it("sin sesión lleva al inicio de sesión y recuerda la ruta", () => {
    const respuesta = proxy(peticion("/postulaciones?x=1"));

    const destino = new URL(respuesta.headers.get("location")!);
    expect(destino.pathname).toBe("/login");
    expect(destino.searchParams.get("siguiente")).toBe("/postulaciones?x=1");
  });

  it("clasifica rutas y evita redirecciones abiertas", () => {
    expect(rolDeRuta("/vacantes/3")).toBe("candidato");
    expect(rolDeRuta("/vacantes-falsas")).toBeNull();
    expect(rutaInternaSegura("//malicioso.test")).toBeNull();
    expect(rutaInternaSegura("https://malicioso.test")).toBeNull();
    expect(rutaInternaSegura("/perfil")).toBe("/perfil");
  });
});

describe("dirección de la API", () => {
  it("acepta la dirección interna sin esquema", async () => {
    const { urlApi } = await import("@/lib/api-servidor");
    vi.stubEnv("API_BASE_URL", "perfilrapido-api:10000");
    expect(urlApi("/vacantes")).toBe("http://perfilrapido-api:10000/vacantes");
    vi.stubEnv("API_BASE_URL", "https://api.ejemplo.test/");
    expect(urlApi("vacantes")).toBe("https://api.ejemplo.test/vacantes");
    vi.unstubAllEnvs();
  });
});

describe("origen detrás de un proxy (Render)", () => {
  function peticionDetrasDeProxy(origin: string) {
    // Render termina HTTPS: Next.js recibe HTTP en una dirección interna.
    return new NextRequest("http://10.0.0.5:10000/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ correo: "admin@ejemplo.test", contrasena: "x" }),
      headers: {
        "content-type": "application/json",
        origin,
        "x-forwarded-host": "perfilrapido-web.onrender.com",
        "x-forwarded-proto": "https",
      },
    });
  }

  it("acepta el inicio de sesión desde el sitio público con HTTPS", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(SESION_API)));

    const respuesta = await login(peticionDetrasDeProxy("https://perfilrapido-web.onrender.com"));

    expect(respuesta.status).toBe(200);
  });

  it("sigue rechazando otro sitio", async () => {
    const fetchSimulado = vi.fn();
    vi.stubGlobal("fetch", fetchSimulado);

    const respuesta = await login(peticionDetrasDeProxy("https://malicioso.onrender.com"));

    expect(respuesta.status).toBe(403);
    expect(fetchSimulado).not.toHaveBeenCalled();
  });
});
