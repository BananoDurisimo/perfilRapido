/** Pruebas del portal del candidato: vacantes y postulación (T21). */

import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { BotonPostulacion } from "@/features/job-applications/components/BotonPostulacion";
import { MisPostulaciones } from "@/features/job-applications/components/MisPostulaciones";
import { PuntoNovedades } from "@/features/job-applications/components/PuntoNovedades";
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
  it("lista las vacantes publicadas y las filtra a medida que se escribe", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([VACANTE, { ...VACANTE, id: 8, cargo: "Diseñadora", requisitos: [] }]),
    );
    render(<BuscadorVacantes />);

    expect(await screen.findByRole("link", { name: "Analista de datos" })).toHaveAttribute(
      "href",
      "/vacantes/7",
    );
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/backend/vacantes");

    const campo = screen.getByLabelText("Buscar por palabra clave");

    // Sin tildes ni mayúsculas, y sin volver a consultar la API.
    fireEvent.change(campo, { target: { value: "DISENADORA" } });
    expect(await screen.findByText("1 vacante")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Analista de datos" })).not.toBeInTheDocument();

    fireEvent.change(campo, { target: { value: "kotlin" } });
    expect(await screen.findByText(/No hay vacantes publicadas que coincidan/)).toBeInTheDocument();
    expect(fetchSimulado).toHaveBeenCalledTimes(1);
  });

  it("con hoja de vida muestra solo las relacionadas y deja ver todas", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([
        { ...VACANTE, recomendada: true },
        { ...VACANTE, id: 8, cargo: "Enfermero(a) de urgencias" },
      ]),
    );
    render(<BuscadorVacantes />);

    expect(await screen.findAllByRole("heading", { level: 2 })).toHaveLength(1);
    expect(screen.queryByText("Enfermero(a) de urgencias")).not.toBeInTheDocument();
    expect(screen.getByText(/Relacionadas con su hoja de vida/)).toBeInTheDocument();
    const relacionadas = screen.getByRole("button", {
      name: "Relacionadas con mi hoja de vida (1)",
    });
    expect(relacionadas).toHaveAttribute("aria-pressed", "true");

    fireEvent.click(screen.getByRole("button", { name: "Todas (2)" }));

    // Todas, en el orden de la API: la relacionada primero y con su marca.
    const titulos = screen.getAllByRole("heading", { level: 2 });
    expect(titulos.map((h) => h.textContent)).toEqual([
      "Analista de datos",
      "Enfermero(a) de urgencias",
    ]);
    expect(screen.getAllByText("Recomendada para su perfil")).toHaveLength(1);
    expect(screen.getByText(/Primero, las que más encajan con su perfil/)).toBeInTheDocument();
  });

  it("si la búsqueda no está entre las relacionadas, ofrece buscar en todas", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([
        { ...VACANTE, recomendada: true },
        { ...VACANTE, id: 8, cargo: "Enfermero(a) de urgencias" },
      ]),
    );
    render(<BuscadorVacantes />);
    await screen.findAllByRole("heading", { level: 2 });

    fireEvent.change(screen.getByLabelText("Buscar por palabra clave"), {
      target: { value: "enfermero" },
    });
    fireEvent.click(await screen.findByRole("button", { name: "Buscar en todas las vacantes" }));

    expect(await screen.findByText("Enfermero(a) de urgencias")).toBeInTheDocument();
  });

  it("sin vacantes relacionadas (o sin hoja de vida) muestra todas, sin filtro", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([VACANTE, { ...VACANTE, id: 8, cargo: "Enfermero(a) de urgencias" }]),
    );
    render(<BuscadorVacantes />);

    expect(await screen.findAllByRole("heading", { level: 2 })).toHaveLength(2);
    expect(screen.queryByRole("group", { name: "Qué vacantes mostrar" })).not.toBeInTheDocument();
  });

  it("en inglés muestra los textos de la vacante en inglés y los busca en los dos idiomas", async () => {
    const textos = {
      cargo: "Data analyst",
      descripcion: "Business data analysis.",
      formacion_requerida: null,
      experiencia_requerida: "2 years",
      salario: "COP $3,500,000 per month",
      requisitos: [{ habilidad: "sql", nivel: null }],
    };
    document.documentElement.lang = "en";
    fetchSimulado.mockReturnValue(respuestaJson([{ ...VACANTE, traducciones: { en: textos } }]));
    render(
      <BuscadorVacantes>
        <PrimeraVacante />
      </BuscadorVacantes>,
    );

    const ficha = within(await screen.findByRole("article"));
    expect(ficha.getByRole("heading", { name: "Data analyst" })).toBeInTheDocument();
    expect(ficha.getByText("COP $3,500,000 per month")).toBeInTheDocument();
    expect(ficha.getByText("Full time")).toBeInTheDocument();

    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "analista" } });
    expect(screen.getByRole("link", { name: "Data analyst" })).toBeInTheDocument();
    document.documentElement.lang = "es";
  });
});

describe("novedades de las postulaciones", () => {
  const POSTULACION = {
    id: 5,
    vacante_id: 7,
    cargo: "Analista de datos",
    estado: "en_revision",
    fecha: "2026-12-01T12:00:00Z",
    novedad: true,
    fecha_cambio_estado: "2026-12-02T12:00:00Z",
  };

  it("el menú muestra el punto y la lista resalta el cambio y lo marca como visto", async () => {
    let vistas = false;
    fetchSimulado.mockImplementation((url: string, init?: RequestInit) => {
      if (url.endsWith("/vistas")) {
        vistas = true;
        expect(JSON.parse(String(init?.body))).toEqual({ ids: [5] });
        return Promise.resolve(new Response(null, { status: 204 }));
      }
      if (url.endsWith("/novedades")) return respuestaJson({ cantidad: vistas ? 0 : 1 });
      return respuestaJson([POSTULACION]);
    });

    const { unmount } = render(<PuntoNovedades ruta="/postulaciones" />);
    expect(await screen.findByText("1 postulación cambió de estado")).toBeInTheDocument();
    unmount();

    render(
      <>
        <PuntoNovedades ruta="/postulaciones" />
        <MisPostulaciones />
      </>,
    );
    expect(await screen.findByText("Cambio reciente")).toBeInTheDocument();
    await waitFor(() =>
      expect(screen.queryByText("1 postulación cambió de estado")).not.toBeInTheDocument(),
    );
    // Mientras se ve la página, el resaltado se conserva.
    expect(screen.getByText("Cambio reciente")).toBeInTheDocument();
  });
});

describe("citación del candidato seleccionado", () => {
  const SELECCIONADA = {
    id: 3,
    vacante_id: 7,
    cargo: "Analista de datos",
    estado: "seleccionada",
    fecha: "2026-12-01T12:00:00Z",
    novedad: false,
    citacion: {
      direccion: "Calle 10 # 5-20, oficina 301",
      fecha: "2026-12-10",
      hora: "14:30:00",
      telefono: "300 111 2233",
    },
  };

  it("el botón muestra la misma información del correo", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([SELECCIONADA, { ...SELECCIONADA, id: 4, estado: "recibida", citacion: null }]),
    );
    render(<MisPostulaciones />);

    const botones = await screen.findAllByRole("button", { name: /^Citación/ });
    expect(botones).toHaveLength(1); // Solo en la seleccionada.
    fireEvent.click(botones[0]);

    const dialogo = await screen.findByRole("dialog", {
      name: "¡Felicitaciones! Tu postulación fue seleccionada",
    });
    const ver = within(dialogo);
    // Los mismos datos que el reclutador escribe al seleccionar.
    expect(ver.getAllByRole("term").map((d) => d.textContent)).toEqual([
      "Fecha",
      "Hora",
      "Lugar",
      "Teléfono de contacto",
    ]);
    expect(ver.getByText(/revisó tu postulación a Analista de datos/)).toBeInTheDocument();
    expect(ver.getByText("Calle 10 # 5-20, oficina 301")).toBeInTheDocument();
    expect(ver.getByText("jueves 10 de diciembre de 2026")).toBeInTheDocument();
    expect(ver.getByText("2:30 p. m. (hora de Colombia)")).toBeInTheDocument();
    expect(ver.getByRole("link", { name: "300 111 2233" })).toHaveAttribute(
      "href",
      "tel:3001112233",
    );

    fireEvent.click(ver.getByRole("button", { name: "Cerrar" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
  });

  it("una selección anterior, sin citación guardada, remite al correo", async () => {
    fetchSimulado.mockReturnValue(respuestaJson([{ ...SELECCIONADA, citacion: null }]));
    render(<MisPostulaciones />);

    fireEvent.click(await screen.findByRole("button", { name: /^Citación/ }));

    expect(await screen.findByText(/se enviaron a su correo/)).toBeInTheDocument();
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

  /** La consulta de sus postulaciones devuelve `previas`; la postulación, `respuesta`. */
  function simularApi(respuesta: () => Promise<Response>, previas: unknown[] = []) {
    fetchSimulado.mockImplementation((_url: string, init?: RequestInit) =>
      init?.method === "POST" ? respuesta() : respuestaJson(previas),
    );
  }

  function llamadaPost() {
    return fetchSimulado.mock.calls.find(([, init]) => init?.method === "POST");
  }

  it("si ya se postuló, muestra el estado en lugar del botón", async () => {
    simularApi(
      () => respuestaJson({}),
      [{ id: 3, vacante_id: 7, cargo: "Analista", estado: "seleccionada", fecha: "2026-12-01" }],
    );
    render(<BotonPostulacion vacanteId={7} />);

    expect(await screen.findByText("Ya te postulaste a esta vacante.")).toBeInTheDocument();
    expect(screen.getByText("Seleccionada")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Postularme" })).not.toBeInTheDocument();
  });

  it("envía la postulación y confirma", async () => {
    simularApi(() => respuestaJson({ id: 1, estado: "recibida" }, 201));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByText(/Te postulaste a esta vacante/)).toBeInTheDocument();
    const [url, init] = llamadaPost()!;
    expect(url).toBe("/api/backend/candidato/postulaciones");
    expect(JSON.parse(init.body)).toEqual({ vacante_id: 7 });
  });

  it("muestra la postulación duplicada (CP-09)", async () => {
    simularApi(() => error("POSTULACION_DUPLICADA", "Ya te postulaste.", 409));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Ya te postulaste.");
    expect(screen.getByRole("link", { name: "Ver mis postulaciones" })).toBeInTheDocument();
  });

  it("sin hoja de vida lleva a cargarla", async () => {
    simularApi(() => error("SIN_HOJA_DE_VIDA", "Carga tu hoja de vida.", 400));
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
    simularApi(() => error("VACANTE_NO_PUBLICADA", "La vacante se cerró.", 409));
    render(<BotonPostulacion vacanteId={7} />);

    fireEvent.click(screen.getByRole("button", { name: "Postularme" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("La vacante se cerró.");
  });
});
