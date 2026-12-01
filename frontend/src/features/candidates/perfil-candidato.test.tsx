/** Pruebas del perfil y las postulaciones del candidato (T22). */

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  CargaHojaDeVida,
  TAMANO_MAXIMO,
  validarArchivo,
} from "@/features/candidates/components/CargaHojaDeVida";
import { EdicionPerfil } from "@/features/candidates/components/EdicionPerfil";
import { EliminarCuenta } from "@/features/candidates/components/EliminarCuenta";
import { MisPostulaciones } from "@/features/job-applications/components/MisPostulaciones";
import type { Perfil } from "@/lib/esquemas";

const navegacion = vi.hoisted(() => ({ replace: vi.fn(), refresh: vi.fn() }));
vi.mock("next/navigation", () => ({
  useRouter: () => navegacion,
}));

const PERFIL: Perfil = {
  telefono: "3001234567",
  formacion: "Ingeniería de sistemas",
  experiencia: "Analista de datos",
  certificaciones: null,
  habilidades: ["python", "sql"],
  requiere_revision: true,
  tiene_hoja_de_vida: true,
  fecha_carga_hoja_de_vida: "2026-12-01T12:00:00Z",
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
  vi.clearAllMocks();
});

describe("carga de hoja de vida", () => {
  it("valida formato y tamaño antes de enviar (CP-07)", () => {
    expect(validarArchivo(new File(["x"], "hoja.exe"))).toMatch(/PDF o DOCX/);
    const grande = new File(["x"], "hoja.pdf");
    Object.defineProperty(grande, "size", { value: TAMANO_MAXIMO + 1 });
    expect(validarArchivo(grande)).toMatch(/5 MB/);
    expect(validarArchivo(new File(["%PDF"], "Hoja.PDF"))).toBeNull();
  });

  it("envía el archivo como cuerpo binario con su nombre", async () => {
    fetchSimulado.mockReturnValue(respuestaJson(PERFIL));
    const onCargada = vi.fn();
    render(<CargaHojaDeVida onCargada={onCargada} />);

    const archivo = new File(["%PDF-1.4"], "Hoja de vida Peña.pdf", { type: "application/pdf" });
    fireEvent.change(screen.getByLabelText("Seleccionar archivo"), {
      target: { files: [archivo] },
    });
    fireEvent.click(screen.getByRole("button", { name: "Cargar hoja de vida" }));

    await waitFor(() => expect(onCargada).toHaveBeenCalledWith(PERFIL));
    const [url, init] = fetchSimulado.mock.calls[0];
    expect(url).toBe("/api/backend/candidato/hoja-de-vida");
    expect(init.method).toBe("PUT");
    expect(init.body).toBe(archivo);
    expect(init.headers["X-Nombre-Archivo"]).toBe(encodeURIComponent("Hoja de vida Peña.pdf"));
  });

  it("muestra el error y no envía un archivo no permitido", () => {
    render(<CargaHojaDeVida onCargada={vi.fn()} />);

    fireEvent.change(screen.getByLabelText("Seleccionar archivo"), {
      target: { files: [new File(["x"], "foto.png")] },
    });

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Solo se admiten hojas de vida en PDF o DOCX.",
    );
    expect(screen.getByRole("button", { name: "Cargar hoja de vida" })).toBeDisabled();
  });
});

describe("edición del perfil", () => {
  it("muestra el aviso de revisión y guarda los cambios", async () => {
    fetchSimulado.mockReturnValue(respuestaJson({ ...PERFIL, habilidades: ["python", "excel"] }));
    const onGuardado = vi.fn();
    render(<EdicionPerfil perfil={PERFIL} onGuardado={onGuardado} />);

    expect(screen.getByText(/Encontramos texto oculto/)).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText("Habilidades"), {
      target: { value: "python,  excel , " },
    });
    fireEvent.click(screen.getByRole("button", { name: "Guardar cambios" }));

    await waitFor(() => expect(onGuardado).toHaveBeenCalled());
    const cuerpo = JSON.parse(fetchSimulado.mock.calls[0][1].body);
    expect(cuerpo.habilidades).toEqual(["python", "excel"]);
    expect(cuerpo.telefono).toBe("3001234567");
  });
});

describe("eliminación de la cuenta", () => {
  it("exige confirmar y luego elimina y cierra la sesión", async () => {
    fetchSimulado.mockImplementation(() => respuestaJson(null, 204));
    render(<EliminarCuenta />);
    fireEvent.change(screen.getByLabelText("Contraseña actual"), {
      target: { value: "clave-segura-123" },
    });

    fireEvent.click(screen.getByRole("button", { name: "Eliminar mi cuenta" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(/Marque la casilla/);
    expect(fetchSimulado).not.toHaveBeenCalled();

    fireEvent.click(screen.getByLabelText(/Entiendo que se eliminarán/));
    fireEvent.click(screen.getByRole("button", { name: "Eliminar mi cuenta" }));

    await waitFor(() => expect(navegacion.replace).toHaveBeenCalledWith("/"));
    expect(fetchSimulado.mock.calls[0][0]).toBe("/api/backend/candidato/cuenta/eliminar");
    expect(fetchSimulado.mock.calls[1][0]).toBe("/api/auth/logout");
  });
});

describe("mis postulaciones", () => {
  it("muestra vacante, fecha y estado sin análisis (RF-12)", async () => {
    fetchSimulado.mockReturnValue(
      respuestaJson([
        {
          id: 1,
          vacante_id: 7,
          cargo: "Analista de datos",
          estado: "en_revision",
          fecha: "2026-12-01T12:00:00Z",
        },
      ]),
    );

    render(<MisPostulaciones />);

    expect(await screen.findByRole("link", { name: "Analista de datos" })).toBeInTheDocument();
    expect(screen.getByText("En revisión")).toBeInTheDocument();
    expect(screen.queryByText(/coincidencia|análisis/i)).not.toBeInTheDocument();
  });
});
