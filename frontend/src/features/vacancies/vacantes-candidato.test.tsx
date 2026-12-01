/** Pruebas del portal del candidato: vacantes y postulación (T21). */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { BotonPostulacion } from "@/features/job-applications/components/BotonPostulacion";
import { BuscadorVacantes } from "@/features/vacancies/components/BuscadorVacantes";
import type { Vacante } from "@/lib/esquemas";

const VACANTE: Vacante = {
  id: 7,
  cargo: "Analista de datos",
  descripcion: "Análisis de información comercial.",
  formacion_requerida: null,
  experiencia_requerida: "2 años",
  estado: "publicada",
  fecha_creacion: "2026-12-01T12:00:00Z",
  requisitos: [{ habilidad: "sql", nivel: null }],
};

function respuestaJson(datos: unknown, estado = 200) {
  return Promise.resolve(
    new Response(JSON.stringify(datos), {
      status: estado,
      headers: { "Content-Type": "application/json" },
    }),
  );
}

let fetchSimulado: ReturnType<typeof vi.fn>;

beforeEach(() => {
  fetchSimulado = vi.fn();
  vi.stubGlobal("fetch", fetchSimulado);
});

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("buscador de vacantes", () => {
  it("lista las vacantes publicadas y busca por palabra clave", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([VACANTE]))
      .mockReturnValueOnce(respuestaJson([]));
    render(<BuscadorVacantes />);

    expect(await screen.findByRole("link", { name: "Analista de datos" })).toHaveAttribute(
      "href",
      "/vacantes/7",
    );
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/backend/vacantes");

    fireEvent.change(screen.getByLabelText("Buscar por palabra clave"), {
      target: { value: "kotlin" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Buscar" }));

    expect(await screen.findByText(/No hay vacantes publicadas que coincidan/)).toBeInTheDocument();
    expect(fetchSimulado.mock.calls[1][0]).toBe("/api/backend/vacantes?q=kotlin");
  });
});

describe("postulación", () => {
  function error(codigo: string, mensaje: string, estado: number) {
    return respuestaJson({ error: { codigo, mensaje } }, estado);
  }

  it("envía la postulación y confirma", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ id: 1, estado: "recibida" }, 201));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByText(/Te postulaste a esta vacante/)).toBeInTheDocument();
    const [url, init] = fetchSimulado.mock.calls[0];
    expect(url).toBe("/api/backend/candidato/postulaciones");
    expect(JSON.parse(init.body)).toEqual({ vacante_id: 7 });
  });

  it("muestra la postulación duplicada (CP-09)", async () => {
    fetchSimulado.mockReturnValue(error("POSTULACION_DUPLICADA", "Ya te postulaste.", 409));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Ya te postulaste.");
    expect(screen.getByRole("link", { name: "Ver mis postulaciones" })).toBeInTheDocument();
  });

  it("sin hoja de vida lleva a cargarla", async () => {
    fetchSimulado.mockReturnValue(error("SIN_HOJA_DE_VIDA", "Carga tu hoja de vida.", 400));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    await waitFor(() =>
      expect(screen.getByRole("link", { name: "Cargar mi hoja de vida" })).toHaveAttribute(
        "href",
        "/perfil",
      ),
    );
  });

  it("informa si la vacante ya no está disponible", async () => {
    fetchSimulado.mockReturnValue(error("VACANTE_NO_PUBLICADA", "La vacante se cerró.", 409));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("La vacante se cerró.");
  });
});
