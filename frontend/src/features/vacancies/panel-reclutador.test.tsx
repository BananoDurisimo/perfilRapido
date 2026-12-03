/** Pruebas del panel del reclutador: dashboard y vacantes (T23). */

import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { DashboardReclutador } from "@/features/vacancies/components/DashboardReclutador";
import { FormularioVacante } from "@/features/vacancies/components/FormularioVacante";
import { VacantesReclutador } from "@/features/vacancies/components/VacantesReclutador";
import type { PostulacionReclutador, Vacante } from "@/lib/esquemas";

const BORRADOR: Vacante = {
  id: 3,
  cargo: "Analista de datos",
  descripcion: "Análisis de información comercial.",
  formacion_requerida: null,
  experiencia_requerida: null,
  salario: null,
  tipo_contrato: null,
  jornada: null,
  modalidad: null,
  estado: "borrador",
  fecha_creacion: "2026-12-01T12:00:00Z",
  requisitos: [],
};

function respuestaJson(datos: unknown, estado = 200) {
  return Promise.resolve(
    new Response(estado === 204 ? null : JSON.stringify(datos), {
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
  vi.restoreAllMocks();
});

describe("dashboard", () => {
  it("muestra el resumen de vacantes, postulaciones y análisis", async () => {
    const postulacion = (
      id: number,
      datos: Partial<PostulacionReclutador>,
    ): PostulacionReclutador => ({
      id,
      vacante_id: 3,
      candidato_id: id,
      nombre_candidato: `Persona ${id}`,
      cargo: "Analista de datos",
      estado: "recibida",
      fecha: "2026-11-01T12:00:00Z",
      requiere_revision: false,
      estado_analisis: "completado",
      nivel_coincidencia: null,
      habilidades_detectadas: [],
      habilidades_detectadas_en: [],
      ...datos,
    });
    fetchSimulado.mockImplementation((url: string) =>
      url.endsWith("/resumen")
        ? respuestaJson({
            vacantes_por_estado: { publicada: 2, borrador: 1 },
            postulaciones_por_estado: { recibida: 4, en_revision: 1 },
            analisis_por_nivel: { alto: 2, medio: 1 },
            analisis_pendientes: 1,
            analisis_con_error: 1,
            perfiles_en_revision: 1,
          })
        : respuestaJson([
            postulacion(1, { nivel_coincidencia: "alto", habilidades_detectadas: ["sql"] }),
            postulacion(2, { nivel_coincidencia: "medio" }),
            postulacion(3, { estado_analisis: "error" }),
            postulacion(4, { requiere_revision: true }),
            postulacion(5, { requiere_revision: true, estado: "en_revision" }),
          ]),
    );

    render(<DashboardReclutador />);

    const vacantes = await screen.findByRole("heading", { name: "Vacantes" });
    expect(within(vacantes.closest("section")!).getByText("3")).toBeInTheDocument();
    const postulaciones = screen
      .getByRole("heading", { name: "Postulaciones" })
      .closest("section")!;
    expect(within(postulaciones).getByText("5")).toBeInTheDocument();

    // El análisis dice qué postulaciones hay en cada grupo.
    const analisis = screen.getByRole("heading", { name: "Análisis" }).closest("section")!;
    const enAnalisis = within(analisis);
    expect(
      await enAnalisis.findByRole("heading", { name: "Coincidencia alta" }),
    ).toBeInTheDocument();
    expect(enAnalisis.getByRole("link", { name: "Persona 1" })).toHaveAttribute(
      "href",
      "/reclutador/postulaciones/1",
    );
    expect(enAnalisis.queryByRole("link", { name: "Persona 3" })).not.toBeInTheDocument();

    fireEvent.click(enAnalisis.getByRole("button", { name: /Con error/ }));

    expect(enAnalisis.getByRole("link", { name: "Persona 3" })).toBeInTheDocument();
    expect(enAnalisis.getByRole("button", { name: "Reintentar análisis" })).toBeInTheDocument();

    // Un perfil marcado sale del grupo cuando el reclutador cambia su estado.
    fireEvent.click(enAnalisis.getByRole("button", { name: /Perfiles para revisar/ }));

    expect(enAnalisis.getByRole("link", { name: "Persona 4" })).toBeInTheDocument();
    expect(enAnalisis.queryByRole("link", { name: "Persona 5" })).not.toBeInTheDocument();
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/backend/reclutador/resumen");
  });
});

describe("formulario de vacante", () => {
  it("crea la vacante con sus requisitos", async () => {
    fetchSimulado.mockReturnValue(respuestaJson(BORRADOR, 201));
    const onGuardada = vi.fn();
    render(<FormularioVacante onGuardada={onGuardada} />);

    fireEvent.change(screen.getByLabelText("Cargo"), { target: { value: "Analista de datos" } });
    fireEvent.change(screen.getByLabelText("Descripción"), {
      target: { value: "Análisis de información comercial." },
    });
    fireEvent.change(screen.getByLabelText("Habilidad 1"), { target: { value: "SQL" } });
    fireEvent.click(screen.getByRole("button", { name: "Agregar habilidad" }));
    fireEvent.change(screen.getByLabelText("Habilidad 2"), { target: { value: "Power BI" } });
    fireEvent.change(screen.getAllByLabelText("Nivel (opcional)")[1], {
      target: { value: "intermedio" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Crear vacante (borrador)" }));

    await waitFor(() => expect(onGuardada).toHaveBeenCalledWith(BORRADOR));
    const [url, init] = fetchSimulado.mock.calls[0];
    expect(url).toBe("/api/backend/reclutador/vacantes");
    expect(JSON.parse(init.body).requisitos).toEqual([
      { habilidad: "SQL" },
      { habilidad: "Power BI", nivel: "intermedio" },
    ]);
  });

  it("valida los campos obligatorios", async () => {
    render(<FormularioVacante onGuardada={vi.fn()} />);

    fireEvent.click(screen.getByRole("button", { name: "Crear vacante (borrador)" }));

    expect(await screen.findByText("Escriba el cargo.")).toBeInTheDocument();
    expect(fetchSimulado).not.toHaveBeenCalled();
  });
});

describe("listado de vacantes", () => {
  it("publica un borrador y lo elimina con confirmación", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([BORRADOR]))
      .mockReturnValueOnce(respuestaJson({ ...BORRADOR, estado: "publicada" }));
    render(<VacantesReclutador />);

    fireEvent.click(await screen.findByRole("button", { name: "Publicar" }));

    expect(await screen.findByText("Estado: Publicada")).toBeInTheDocument();
    expect(fetchSimulado.mock.calls[1][0]).toBe("/api/backend/reclutador/vacantes/3/publicar");
    expect(screen.getByRole("button", { name: "Cerrar vacante" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Eliminar borrador" })).not.toBeInTheDocument();
  });

  it("elimina un borrador tras confirmar", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([BORRADOR]))
      .mockReturnValueOnce(respuestaJson(null, 204));
    render(<VacantesReclutador />);

    fireEvent.click(await screen.findByRole("button", { name: "Eliminar borrador" }));

    await waitFor(() => expect(screen.queryByText("Analista de datos")).not.toBeInTheDocument());
    expect(fetchSimulado.mock.calls[1][1].method).toBe("DELETE");
  });
});
