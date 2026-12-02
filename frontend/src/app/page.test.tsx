import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import HomePage from "./page";

afterEach(() => vi.unstubAllGlobals());

// Prueba de ejemplo (T03): la página de inicio muestra el nombre de la aplicación.
describe("HomePage", () => {
  it("muestra el título PerfilRápido", () => {
    // El carrusel consulta las vacantes; aquí queda cargando.
    vi.stubGlobal(
      "fetch",
      vi.fn(() => new Promise(() => {})),
    );
    render(<HomePage />);

    expect(screen.getByRole("heading", { name: "PerfilRápido" })).toBeInTheDocument();
  });
});
