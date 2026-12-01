import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "./page";

// Prueba de ejemplo (T03): la página de inicio muestra el nombre de la aplicación.
describe("HomePage", () => {
  it("muestra el título PerfilRápido", () => {
    render(<HomePage />);

    expect(screen.getByRole("heading", { name: "PerfilRápido" })).toBeInTheDocument();
  });
});
