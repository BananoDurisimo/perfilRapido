/** Pruebas del cambio de tema claro y oscuro. */

import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { BotonTema } from "@/components/BotonTema";
import { SCRIPT_TEMA } from "@/lib/tema";

const raiz = document.documentElement;

beforeEach(() => {
  localStorage.clear();
  delete raiz.dataset.tema;
});

afterEach(() => vi.unstubAllGlobals());

function ejecutarScript(sistemaOscuro: boolean) {
  vi.stubGlobal("matchMedia", () => ({ matches: sistemaOscuro }));
  new Function(SCRIPT_TEMA)();
}

describe("BotonTema", () => {
  it("alterna el tema y recuerda la elección", async () => {
    render(<BotonTema />);

    fireEvent.click(screen.getByRole("button", { name: "Cambiar a tema oscuro" }));
    expect(raiz.dataset.tema).toBe("oscuro");
    expect(localStorage.getItem("perfilrapido-tema")).toBe("oscuro");

    fireEvent.click(await screen.findByRole("button", { name: "Cambiar a tema claro" }));
    expect(raiz.dataset.tema).toBe("claro");
  });
});

describe("tema inicial", () => {
  it("usa la preferencia del sistema si no hay elección", () => {
    ejecutarScript(true);
    expect(raiz.dataset.tema).toBe("oscuro");
  });

  it("la elección guardada gana a la del sistema", () => {
    localStorage.setItem("perfilrapido-tema", "claro");
    ejecutarScript(true);
    expect(raiz.dataset.tema).toBe("claro");
  });
});
