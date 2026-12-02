/** Pruebas del cambio de idioma. */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it } from "vitest";

import { BotonIdioma } from "@/components/BotonIdioma";
import { IdiomaDocumento } from "@/components/IdiomaDocumento";
import { Aviso, Titulo } from "@/components/ui";
import { T } from "@/components/T";
import { SCRIPT_IDIOMA } from "@/lib/idioma";

const raiz = document.documentElement;

beforeEach(() => {
  localStorage.clear();
  raiz.lang = "es";
});

afterEach(() => {
  raiz.lang = "es";
});

describe("BotonIdioma", () => {
  it("cambia todos los textos a inglés, lo recuerda y permite volver", async () => {
    render(
      <>
        <BotonIdioma />
        <Titulo>
          <T>Mi perfil</T>
        </Titulo>
        <Aviso tipo="error">El correo o la contraseña no son válidos.</Aviso>
      </>,
    );
    expect(screen.getByRole("heading", { name: "Mi perfil" })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Switch to English" }));

    expect(await screen.findByRole("heading", { name: "My profile" })).toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent("The email or password is not valid.");
    expect(raiz.lang).toBe("en");
    expect(localStorage.getItem("perfilrapido-idioma")).toBe("en");

    fireEvent.click(screen.getByRole("button", { name: "Cambiar a español" }));
    expect(await screen.findByRole("heading", { name: "Mi perfil" })).toBeInTheDocument();
  });

  it("traduce el título de la pestaña y lo devuelve al español", async () => {
    document.title = "Mis postulaciones · PerfilRápido";
    render(
      <>
        <IdiomaDocumento />
        <BotonIdioma />
      </>,
    );
    expect(raiz.dataset.idiomaListo).toBe("si");

    fireEvent.click(screen.getByRole("button", { name: "Switch to English" }));
    await waitFor(() => expect(document.title).toBe("My applications · PerfilRápido"));

    // Al navegar, Next.js pone el título de la otra página en español.
    document.title = "Mi perfil · PerfilRápido";
    await waitFor(() => expect(document.title).toBe("My profile · PerfilRápido"));

    fireEvent.click(await screen.findByRole("button", { name: "Cambiar a español" }));
    await waitFor(() => expect(document.title).toBe("Mi perfil · PerfilRápido"));
  });
});

describe("idioma inicial", () => {
  it("es español salvo que se haya elegido inglés", () => {
    new Function(SCRIPT_IDIOMA)();
    expect(raiz.lang).toBe("es");

    localStorage.setItem("perfilrapido-idioma", "en");
    new Function(SCRIPT_IDIOMA)();
    expect(raiz.lang).toBe("en");
  });
});
