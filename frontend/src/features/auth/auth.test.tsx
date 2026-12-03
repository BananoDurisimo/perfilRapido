/** Pruebas de las pantallas de acceso (T20) con React Testing Library. */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { FormularioLogin } from "@/features/auth/components/FormularioLogin";
import { FormularioRegistro } from "@/features/auth/components/FormularioRegistro";
import { VerificacionCorreo } from "@/features/auth/components/VerificacionCorreo";

const navegacion = vi.hoisted(() => ({
  replace: vi.fn(),
  refresh: vi.fn(),
  parametros: new URLSearchParams(),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: navegacion.replace, refresh: navegacion.refresh }),
  useSearchParams: () => navegacion.parametros,
  usePathname: () => "/",
}));

function respuestaJson(datos: unknown, estado = 200) {
  return Promise.resolve(
    new Response(JSON.stringify(datos), {
      status: estado,
      headers: { "Content-Type": "application/json" },
    }),
  );
}

function escribir(etiqueta: string | RegExp, valor: string) {
  fireEvent.change(screen.getByLabelText(etiqueta), { target: { value: valor } });
}

let fetchSimulado: ReturnType<typeof vi.fn>;

beforeEach(() => {
  fetchSimulado = vi.fn();
  vi.stubGlobal("fetch", fetchSimulado);
  navegacion.parametros = new URLSearchParams();
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("registro de candidato", () => {
  function llenarFormulario() {
    escribir("Nombre completo", "Ana Prueba");
    escribir("Correo electrónico", "ana@ejemplo.test");
    escribir("Contraseña", "clave-segura-123");
    escribir("Confirmar contraseña", "clave-segura-123");
  }

  it("no envía el formulario sin aceptar la política (CP-02)", async () => {
    render(<FormularioRegistro />);
    llenarFormulario();

    fireEvent.click(screen.getByRole("button", { name: "Crear cuenta" }));

    expect(
      await screen.findByText(/Debe aceptar la política de tratamiento de datos/),
    ).toBeInTheDocument();
    expect(fetchSimulado).not.toHaveBeenCalled();
  });

  it("no pide atributos protegidos y enlaza la política", () => {
    render(<FormularioRegistro />);

    const campos = screen.getAllByRole("textbox").map((c) => c.getAttribute("name"));
    expect(campos).toEqual(["nombre", "correo"]);
    expect(screen.getByRole("link", { name: /política de tratamiento de datos/ })).toHaveAttribute(
      "href",
      "/politica-de-datos",
    );
  });

  it("registra y pide revisar el correo (CP-01)", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson({ mensaje: "Cuenta creada. Revisa tu correo.", correo_enviado: true }, 201),
    );
    render(<FormularioRegistro />);
    llenarFormulario();
    fireEvent.click(screen.getByLabelText(/Autorizo el tratamiento/));

    fireEvent.click(screen.getByRole("button", { name: "Crear cuenta" }));

    expect(await screen.findByRole("heading", { name: "Revise su correo" })).toBeInTheDocument();
    const [url, init] = fetchSimulado.mock.calls[0];
    expect(url).toBe("/api/backend/auth/registro");
    expect(JSON.parse(init.body)).toEqual({
      nombre: "Ana Prueba",
      correo: "ana@ejemplo.test",
      contrasena: "clave-segura-123",
      acepta_politica: true,
    });
  });

  it("desde «Revise su correo» se puede retroceder sin perder nombre y correo", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ mensaje: "ok", correo_enviado: true }, 201));
    render(<FormularioRegistro />);
    llenarFormulario();
    fireEvent.click(screen.getByLabelText(/Autorizo el tratamiento/));
    fireEvent.click(screen.getByRole("button", { name: "Crear cuenta" }));
    expect(await screen.findByRole("link", { name: "Ir a iniciar sesión" })).toHaveAttribute(
      "href",
      "/login",
    );

    fireEvent.click(screen.getByRole("button", { name: "Volver al registro" }));

    expect(screen.getByRole("heading", { name: "Crear cuenta de candidato" })).toBeInTheDocument();
    expect(screen.getByLabelText("Nombre completo")).toHaveValue("Ana Prueba");
    expect(screen.getByLabelText("Correo electrónico")).toHaveValue("ana@ejemplo.test");
    expect(screen.getByLabelText("Contraseña")).toHaveValue("");
  });

  it("valida que las contraseñas coincidan", async () => {
    render(<FormularioRegistro />);
    llenarFormulario();
    escribir("Confirmar contraseña", "otra-clave-99");
    fireEvent.click(screen.getByLabelText(/Autorizo el tratamiento/));

    fireEvent.click(screen.getByRole("button", { name: "Crear cuenta" }));

    expect(await screen.findByText("Las contraseñas no coinciden.")).toBeInTheDocument();
  });
});

describe("inicio de sesión", () => {
  function ingresar() {
    escribir("Correo electrónico", "ana@ejemplo.test");
    escribir("Contraseña", "clave-segura-123");
    fireEvent.click(screen.getByRole("button", { name: "Ingresar" }));
  }

  it("lleva a cada rol a su inicio", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ rol: "reclutador", nombre: "Rita" }));
    render(<FormularioLogin />);

    ingresar();

    await waitFor(() => expect(navegacion.replace).toHaveBeenCalledWith("/reclutador"));
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/auth/login");
  });

  it("ingresa con un clic a una cuenta de demostración", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ rol: "candidato", nombre: "Valentina" }));
    render(<FormularioLogin />);

    fireEvent.click(screen.getByRole("button", { name: "Ingresar como Valentina Ríos" }));

    await waitFor(() => expect(navegacion.replace).toHaveBeenCalledWith("/vacantes"));
    const cuerpo = JSON.parse(fetchSimulado.mock.calls[0][1].body);
    expect(cuerpo).toEqual({
      correo: "valentina.rios@demo.perfilrapido.test",
      contrasena: "1234567890",
    });
  });

  it("un candidato sin hoja de vida llega primero a su perfil", async () => {
    navegacion.parametros = new URLSearchParams({ siguiente: "/postulaciones" });
    fetchSimulado
      .mockReturnValueOnce(respuestaJson({ rol: "candidato", nombre: "Ana" }))
      .mockReturnValueOnce(respuestaJson({ tiene_hoja_de_vida: false }));
    render(<FormularioLogin />);

    ingresar();

    await waitFor(() => expect(navegacion.replace).toHaveBeenCalledWith("/perfil"));
    expect(fetchSimulado.mock.calls[1][0]).toBe("/api/backend/candidato/perfil");
  });

  it("vuelve a la ruta pedida si es del mismo rol", async () => {
    navegacion.parametros = new URLSearchParams({ siguiente: "/postulaciones" });
    fetchSimulado
      .mockReturnValueOnce(respuestaJson({ rol: "candidato", nombre: "Ana" }))
      .mockReturnValueOnce(respuestaJson({ tiene_hoja_de_vida: true }));
    render(<FormularioLogin />);

    ingresar();

    await waitFor(() => expect(navegacion.replace).toHaveBeenCalledWith("/postulaciones"));
  });

  it("muestra el error de contraseña incorrecta (CP-04)", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson(
        {
          error: {
            codigo: "CREDENCIALES_INVALIDAS",
            mensaje: "El correo o la contraseña no son válidos.",
          },
        },
        401,
      ),
    );
    render(<FormularioLogin />);

    ingresar();

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "El correo o la contraseña no son válidos.",
    );
    expect(navegacion.replace).not.toHaveBeenCalled();
  });

  it("con el correo sin verificar ofrece reenviar el enlace (CP-03)", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson(
        { error: { codigo: "CORREO_NO_VERIFICADO", mensaje: "Debe verificar su correo." } },
        403,
      ),
    );
    render(<FormularioLogin />);

    ingresar();

    expect(
      await screen.findByRole("link", { name: "Reenviar el enlace de verificación" }),
    ).toHaveAttribute("href", "/verificar-correo");
  });
});

describe("verificación de correo", () => {
  it("activa la cuenta con el enlace", async () => {
    navegacion.parametros = new URLSearchParams({ token: "token-valido-123" });
    fetchSimulado.mockReturnValue(respuestaJson({ mensaje: "ok" }));

    render(<VerificacionCorreo />);

    expect(await screen.findByRole("heading", { name: "Correo verificado" })).toBeInTheDocument();
    expect(JSON.parse(fetchSimulado.mock.calls[0][1].body)).toEqual({
      token: "token-valido-123",
    });
  });

  it("con un enlace vencido ofrece reenviarlo", async () => {
    navegacion.parametros = new URLSearchParams({ token: "token-vencido-123" });
    fetchSimulado.mockReturnValue(
      respuestaJson({ error: { codigo: "ENLACE_INVALIDO", mensaje: "El enlace venció." } }, 400),
    );

    render(<VerificacionCorreo />);

    expect(await screen.findByRole("alert")).toHaveTextContent("El enlace venció.");
    expect(screen.getByRole("button", { name: "Reenviar enlace" })).toBeInTheDocument();
  });
});
