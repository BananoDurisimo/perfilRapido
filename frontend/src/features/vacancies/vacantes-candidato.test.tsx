/** Pruebas del portal del candidato: vacantes y postulación (T21). */

import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { BotonPostulacion } from "@/features/job-applications/components/BotonPostulacion";
import { BuscadorVacantes, PrimeraVacante } from "@/features/vacancies/components/BuscadorVacantes";
import { CarruselVacantes } from "@/features/vacancies/components/CarruselVacantes";
import { DetalleVacante } from "@/features/vacancies/components/DetalleVacante";
import type { Vacante } from "@/lib/esquemas";

const navegacion = vi.hoisted(() => ({
  push: vi.fn(),
  segmento: null as string | null,
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: navegacion.push }),
  useSelectedLayoutSegment: () => navegacion.segmento,
  useParams: () => ({ id: navegacion.segmento ?? "" }),
}));

const VACANTE: Vacante = {
  id: 7,
  cargo: "Analista de datos",
  descripcion: "Análisis de información comercial.",
  formacion_requerida: null,
  experiencia_requerida: "2 años",
  salario: "$3.500.000 mensuales",
  tipo_contrato: "termino_indefinido",
  jornada: "tiempo_completo",
  modalidad: "hibrido",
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
  vi.clearAllMocks();
  navegacion.segmento = null;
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

describe("información de la vacante", () => {
  function esperarFichaCompleta() {
    const ficha = within(screen.getByRole("article"));
    expect(ficha.getByRole("heading", { name: "Analista de datos" })).toBeInTheDocument();
    for (const titulo of ["Resumen", "Descripción", "Habilidades necesarias"]) {
      expect(ficha.getByRole("heading", { name: titulo })).toBeInTheDocument();
    }
    expect(ficha.getByText("$3.500.000 mensuales")).toBeInTheDocument();
    expect(ficha.getByText("Término indefinido")).toBeInTheDocument();
    expect(ficha.getByText("Tiempo completo")).toBeInTheDocument();
    expect(ficha.getByText("Híbrido")).toBeInTheDocument();
    expect(ficha.getByText("sql")).toBeInTheDocument();
    expect(ficha.getByRole("button", { name: "Postularme" })).toBeInTheDocument();
  }

  it("sin elegir muestra la primera de la lista", async () => {
    fetchSimulado.mockReturnValue(respuestaJson([VACANTE]));
    render(
      <BuscadorVacantes>
        <PrimeraVacante />
      </BuscadorVacantes>,
    );

    await screen.findByRole("article");
    esperarFichaCompleta();
  });

  it("muestra la vacante elegida y la marca en la lista", async () => {
    navegacion.segmento = "7";
    fetchSimulado.mockImplementation((url: string) =>
      respuestaJson(url.endsWith("/vacantes/7") ? VACANTE : [{ ...VACANTE, id: 9 }, VACANTE]),
    );
    render(
      <BuscadorVacantes>
        <DetalleVacante />
      </BuscadorVacantes>,
    );

    await screen.findByRole("article");
    esperarFichaCompleta();
    const enlaces = await screen.findAllByRole("link", { name: "Analista de datos" });
    expect(enlaces.map((e) => e.getAttribute("aria-current"))).toEqual([null, "page"]);
    expect(screen.getByRole("link", { name: "Volver a las vacantes" })).toHaveAttribute(
      "href",
      "/vacantes",
    );
  });

  it("una vacante antigua sin resumen lo indica", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([
        { ...VACANTE, salario: null, tipo_contrato: null, jornada: null, modalidad: null },
      ]),
    );
    render(
      <BuscadorVacantes>
        <PrimeraVacante />
      </BuscadorVacantes>,
    );

    await screen.findByRole("article");
    expect(screen.getAllByText("No especificado")).toHaveLength(4);
  });
});

describe("carrusel de la página de inicio", () => {
  it("muestra máximo cinco vacantes y todas llevan al registro", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson(Array.from({ length: 6 }, (_, i) => ({ ...VACANTE, id: i + 1 }))),
    );
    render(<CarruselVacantes />);

    const enlaces = await screen.findAllByRole("link", { name: "Analista de datos" });
    expect(enlaces).toHaveLength(5);
    for (const enlace of enlaces) expect(enlace).toHaveAttribute("href", "/registro");
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/backend/vacantes/destacadas");
    expect(screen.getByRole("button", { name: "Vacantes siguientes" })).toBeInTheDocument();
  });

  it("no aparece si la API falla", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ error: { codigo: "X", mensaje: "X" } }, 503));
    const { container } = render(<CarruselVacantes />);

    await waitFor(() => expect(container).toBeEmptyDOMElement());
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
