/** Pruebas de la revisión de postulaciones por el reclutador (T24). */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { DetallePostulacionReclutador } from "@/features/job-applications/components/DetallePostulacionReclutador";
import { PostulacionesReclutador } from "@/features/job-applications/components/PostulacionesReclutador";
import { PostulacionesVacante } from "@/features/job-applications/components/PostulacionesVacante";
import type { DetallePostulacion, PostulacionReclutador } from "@/lib/esquemas";

vi.mock("next/navigation", () => ({
  useParams: () => ({ id: "9" }),
  useSearchParams: () => new URLSearchParams("analisis=alto"),
}));

const COMPLETADO = {
  estado: "completado" as const,
  fecha_actualizacion: "2026-12-01T12:00:00Z",
  resumen: "Analista con experiencia en SQL.",
  habilidades_detectadas: ["sql"],
  nivel_coincidencia: "alto" as const,
  explicacion: "Cumple SQL y la experiencia requerida.",
  reintentable: false,
};

const DETALLE: DetallePostulacion = {
  id: 9,
  vacante_id: 3,
  cargo: "Analista de datos",
  estado: "recibida",
  fecha: "2026-12-01T12:00:00Z",
  candidato_id: 4,
  nombre_candidato: "Ana Prueba",
  correo_candidato: "ana@ejemplo.test",
  telefono: null,
  formacion: "Ingeniería",
  experiencia: "Analista",
  certificaciones: null,
  habilidades: ["sql"],
  requiere_revision: true,
  analisis: COMPLETADO,
};

function fila(
  id: number,
  nivel: PostulacionReclutador["nivel_coincidencia"],
): PostulacionReclutador {
  return {
    id,
    vacante_id: 3,
    candidato_id: id,
    nombre_candidato: `Candidato ${id}`,
    estado: "recibida",
    fecha: "2026-12-01T12:00:00Z",
    requiere_revision: false,
    estado_analisis: nivel ? "completado" : "error",
    nivel_coincidencia: nivel,
    cargo: "Analista de datos",
    habilidades_detectadas: [],
    habilidades_detectadas_en: [],
  };
}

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

describe("postulaciones de una vacante", () => {
  it("filtra por análisis y por nombre, y muestra el nivel con texto", async () => {
    fetchSimulado.mockImplementation((url: string) =>
      url.endsWith("/postulaciones")
        ? respuestaJson([fila(1, "alto"), fila(2, "bajo"), fila(3, null)])
        : respuestaJson({ cargo: "Analista de datos" }),
    );
    render(<PostulacionesVacante />);

    expect(await screen.findByText("Candidato 1")).toBeInTheDocument();
    expect(screen.getByText("Coincidencia alta", { selector: "span" })).toBeInTheDocument();
    expect(screen.getByText("Con error")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ver revisión de Candidato 1" })).toHaveAttribute(
      "href",
      expect.stringMatching(/^\/reclutador\/postulaciones\/\d+$/),
    );

    fireEvent.change(screen.getByLabelText("Análisis"), { target: { value: "bajo" } });

    expect(screen.queryByText("Candidato 1")).not.toBeInTheDocument();
    expect(screen.getByText("Candidato 2")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Análisis"), { target: { value: "" } });
    fireEvent.change(screen.getByLabelText("Buscar"), { target: { value: "candidato 3" } });

    expect(await screen.findByText("1 postulación")).toBeInTheDocument();
    expect(screen.getByText("Candidato 3")).toBeInTheDocument();
    expect(screen.queryByText("Candidato 2")).not.toBeInTheDocument();
  });

  it("filtra por estado en la API", async () => {
    fetchSimulado.mockImplementation(() => respuestaJson([]));
    render(<PostulacionesVacante />);
    await screen.findByText("No hay postulaciones con estos filtros.");

    fireEvent.change(screen.getByLabelText("Estado"), { target: { value: "en_revision" } });

    await waitFor(() =>
      expect(fetchSimulado.mock.calls.map((c) => c[0])).toContain(
        "/api/backend/reclutador/vacantes/9/postulaciones?estado=en_revision",
      ),
    );
  });
});

describe("postulaciones de todas las vacantes", () => {
  it("aplica el filtro del enlace y cambia el estado desde la lista", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([fila(1, "alto"), fila(2, "bajo")]))
      .mockReturnValueOnce(respuestaJson({ id: 1, estado: "en_revision" }));
    render(<PostulacionesReclutador />);

    expect(await screen.findByText("Candidato 1")).toBeInTheDocument();
    expect(screen.queryByText("Candidato 2")).not.toBeInTheDocument();

    const selector = screen.getByLabelText("Cambiar el estado de Candidato 1");
    fireEvent.change(selector, { target: { value: "en_revision" } });

    await waitFor(() => expect(selector).toHaveValue("en_revision"));
    const [url, init] = fetchSimulado.mock.calls[1];
    expect(url).toBe("/api/backend/reclutador/postulaciones/1/estado");
    expect(JSON.parse(init.body)).toEqual({ estado: "en_revision" });
  });

  it("al no seleccionar confirma antes de enviar el correo y, si falla, deja reintentar", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([fila(1, "alto")]))
      .mockReturnValueOnce(
        respuestaJson({ error: { codigo: "X", mensaje: "No se pudo enviar el correo." } }, 503),
      )
      .mockReturnValueOnce(respuestaJson({ id: 1, estado: "no_seleccionada" }));
    render(<PostulacionesReclutador />);
    const selector = await screen.findByLabelText("Cambiar el estado de Candidato 1");

    fireEvent.change(selector, { target: { value: "no_seleccionada" } });
    expect(screen.getByRole("dialog", { name: "No seleccionar a Candidato 1" })).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Cancelar" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(selector).toHaveValue("recibida");
    expect(fetchSimulado).toHaveBeenCalledTimes(1);

    fireEvent.change(selector, { target: { value: "no_seleccionada" } });
    fireEvent.click(screen.getByRole("button", { name: "Guardar y enviar correo" }));
    expect(await screen.findByText("No se pudo enviar el correo.")).toBeInTheDocument();
    expect(selector).toHaveValue("recibida");

    fireEvent.click(screen.getByRole("button", { name: "Guardar y enviar correo" }));
    expect(await screen.findByText(/Enviamos el correo al candidato/)).toBeInTheDocument();
    expect(selector).toHaveValue("no_seleccionada");
    expect(JSON.parse(fetchSimulado.mock.calls[2][1].body)).toEqual({ estado: "no_seleccionada" });
  });
});

describe("revisión de una postulación", () => {
  afterEach(() => {
    document.documentElement.lang = "es";
  });

  it("en inglés muestra la versión en inglés del análisis", async () => {
    document.documentElement.lang = "en";
    fetchSimulado.mockReturnValueOnce(respuestaJson(DETALLE)).mockReturnValueOnce(
      respuestaJson({
        ...COMPLETADO,
        traduccion_en: {
          resumen: "Analyst with SQL experience.",
          habilidades_detectadas: ["sql"],
          explicacion: "Meets SQL and the required experience.",
        },
      }),
    );
    render(<DetallePostulacionReclutador />);

    expect(await screen.findByText("Meets SQL and the required experience.")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "CV Summary" })).toBeInTheDocument();
    expect(fetchSimulado.mock.calls[1][0]).toBe(
      "/api/backend/reclutador/postulaciones/9/analisis/traduccion",
    );
  });

  it("si la traducción falla, lo avisa y conserva el análisis en español", async () => {
    document.documentElement.lang = "en";
    fetchSimulado
      .mockReturnValueOnce(respuestaJson(DETALLE))
      .mockReturnValueOnce(respuestaJson({ detail: "No disponible" }, 503));
    render(<DetallePostulacionReclutador />);

    expect(await screen.findByText(/could not be translated/)).toBeInTheDocument();
    expect(screen.getByText("Cumple SQL y la experiencia requerida.")).toBeInTheDocument();
    expect(fetchSimulado).toHaveBeenCalledTimes(2);
  });

  it("muestra el análisis, la marca de revisión y el perfil", async () => {
    fetchSimulado.mockReturnValue(respuestaJson(DETALLE));

    render(<DetallePostulacionReclutador />);

    expect(await screen.findByRole("heading", { name: "Ana Prueba" })).toBeInTheDocument();
    expect(screen.getByText("Coincidencia alta")).toBeInTheDocument();
    expect(screen.getByText("Cumple SQL y la experiencia requerida.")).toBeInTheDocument();
    expect(screen.getByText(/texto oculto o instrucciones/)).toBeInTheDocument();
    expect(screen.getByText("ana@ejemplo.test")).toBeInTheDocument();
  });

  it("cambia el estado solo cuando el reclutador lo guarda", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson(DETALLE))
      .mockReturnValueOnce(respuestaJson({ id: 9, estado: "seleccionada" }));
    render(<DetallePostulacionReclutador />);
    await screen.findByRole("heading", { name: "Ana Prueba" });

    fireEvent.change(screen.getByLabelText("Estado de la postulación"), {
      target: { value: "seleccionada" },
    });
    expect(fetchSimulado).toHaveBeenCalledTimes(1);
    fireEvent.click(screen.getByRole("button", { name: "Guardar estado" }));

    // Seleccionar exige los datos del encuentro, que van en el correo.
    const enviar = screen.getByRole("button", { name: "Guardar y enviar correo" });
    fireEvent.click(enviar);
    expect(screen.getByText("Escriba la dirección del encuentro.")).toBeInTheDocument();
    expect(screen.getByText("Elija la fecha.")).toBeInTheDocument();
    expect(screen.getByText("Elija la hora.")).toBeInTheDocument();
    expect(screen.getByText("Escriba un teléfono válido.")).toBeInTheDocument();

    const escribir = (campo: string, valor: string) =>
      fireEvent.change(screen.getByLabelText(campo), { target: { value: valor } });
    escribir("Dirección del encuentro", "Calle 10 # 5-20");
    escribir("Fecha", "2020-01-01");
    escribir("Hora", "14:30");
    escribir("Teléfono de contacto", "3001112233");
    fireEvent.click(enviar);
    expect(screen.getByText(/deben ser futuras/)).toBeInTheDocument();
    expect(fetchSimulado).toHaveBeenCalledTimes(1);

    escribir("Fecha", "2099-12-10");
    fireEvent.click(enviar);

    expect(await screen.findByText(/Enviamos el correo al candidato/)).toBeInTheDocument();
    const [url, init] = fetchSimulado.mock.calls[1];
    expect(url).toBe("/api/backend/reclutador/postulaciones/9/estado");
    expect(JSON.parse(init.body)).toEqual({
      estado: "seleccionada",
      encuentro: {
        direccion: "Calle 10 # 5-20",
        fecha: "2099-12-10",
        hora: "14:30",
        telefono: "3001112233",
      },
    });
  });

  it("permite reintentar un análisis con error", async () => {
    const conError = {
      ...DETALLE,
      analisis: {
        ...COMPLETADO,
        estado: "error" as const,
        nivel_coincidencia: null,
        reintentable: true,
      },
    };
    fetchSimulado
      .mockReturnValueOnce(respuestaJson(conError))
      .mockReturnValueOnce(respuestaJson({ ...conError.analisis, estado: "pendiente" }, 202));
    render(<DetallePostulacionReclutador />);

    fireEvent.click(await screen.findByRole("button", { name: "Reintentar análisis" }));

    expect(await screen.findByText(/El análisis está en proceso/)).toBeInTheDocument();
    expect(fetchSimulado.mock.calls[1][0]).toBe(
      "/api/backend/reclutador/postulaciones/9/analisis/reintentar",
    );
  });
});
