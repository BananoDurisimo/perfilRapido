import { act, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { PaginaInicio } from "@/components/PaginaInicio";
import type { Rol } from "@/lib/rutas";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }) }));

afterEach(() => vi.unstubAllGlobals());

async function mostrar(rol: Rol | null) {
  // El carrusel consulta las vacantes; aquí queda cargando.
  vi.stubGlobal(
    "fetch",
    vi.fn(() => new Promise(() => {})),
  );
  const sesion = Promise.resolve(rol);
  await act(async () => {
    render(<PaginaInicio sesion={sesion} />);
  });
}

describe("página de inicio", () => {
  it("sin sesión ofrece ingresar y registrarse", async () => {
    await mostrar(null);

    expect(screen.getByRole("heading", { name: "PerfilRápido" })).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: "Iniciar sesión" })[0]).toHaveAttribute(
      "href",
      "/login",
    );
    expect(screen.getByRole("link", { name: "Crear cuenta" })).toHaveAttribute("href", "/registro");
    expect(screen.queryByText("Ir a mi panel")).not.toBeInTheDocument();
  });

  it("con sesión lleva al panel y no ofrece ingresar ni registrarse", async () => {
    await mostrar("reclutador");

    expect(screen.getAllByRole("link", { name: "Ir a mi panel" })[0]).toHaveAttribute(
      "href",
      "/reclutador",
    );
    for (const enlace of screen.getAllByRole("link")) {
      expect(["/login", "/registro"]).not.toContain(enlace.getAttribute("href"));
    }

    fireEvent.click(screen.getByRole("button", { name: "Cerrar sesión" }));

    expect(await screen.findByText("Cerrando sesión…")).toBeInTheDocument();
  });
});
