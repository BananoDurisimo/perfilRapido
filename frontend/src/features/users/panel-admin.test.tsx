/** Pruebas del panel del administrador: usuarios y auditoría (T25). */

import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ConsultaAuditoria, TAMANO_PAGINA } from "@/features/audit/components/ConsultaAuditoria";
import { GestionUsuarios } from "@/features/users/components/GestionUsuarios";
import type { UsuarioAdministrado } from "@/lib/esquemas";

const CANDIDATA: UsuarioAdministrado = {
  id: 5,
  nombre: "Ana Prueba",
  correo: "ana@ejemplo.test",
  rol: "candidato",
  estado: "activo",
  correo_verificado: true,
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

describe("gestión de usuarios", () => {
  it("crea un reclutador con su rol", async () => {
    const nueva = {
      ...CANDIDATA,
      id: 9,
      nombre: "Rita",
      correo: "rita@ejemplo.test",
      rol: "reclutador",
    };
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([]))
      .mockReturnValueOnce(respuestaJson(nueva, 201));
    render(<GestionUsuarios />);
    await screen.findByText("No hay cuentas con estos filtros.");
    const formulario = screen
      .getByRole("heading", { name: "Nuevo usuario interno" })
      .closest("section")!;

    fireEvent.change(within(formulario).getByLabelText("Nombre"), { target: { value: "Rita" } });
    fireEvent.change(within(formulario).getByLabelText("Correo"), {
      target: { value: "rita@ejemplo.test" },
    });
    fireEvent.change(within(formulario).getByLabelText("Contraseña inicial"), {
      target: { value: "clave-segura-123" },
    });
    fireEvent.click(within(formulario).getByRole("button", { name: "Crear usuario" }));

    expect(await screen.findByText("Se creó la cuenta de Rita.")).toBeInTheDocument();
    const [url, init] = fetchSimulado.mock.calls[1];
    expect(url).toBe("/api/backend/admin/usuarios");
    expect(JSON.parse(init.body)).toEqual({
      nombre: "Rita",
      correo: "rita@ejemplo.test",
      contrasena: "clave-segura-123",
      rol: "reclutador",
    });
  });

  it("desactiva la cuenta de un candidato y no permite editar sus datos", async () => {
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([CANDIDATA]))
      .mockReturnValueOnce(respuestaJson({ ...CANDIDATA, estado: "inactivo" }));
    render(<GestionUsuarios />);

    const fila = (await screen.findByText("Ana Prueba")).closest("li")!;
    expect(within(fila).queryByRole("button", { name: "Editar" })).not.toBeInTheDocument();
    fireEvent.click(within(fila).getByRole("button", { name: "Desactivar" }));

    expect(await screen.findByText("Cuenta de Ana Prueba desactivada.")).toBeInTheDocument();
    expect(within(fila).getByRole("button", { name: "Reactivar" })).toBeInTheDocument();
    expect(fetchSimulado.mock.calls[1][0]).toBe("/api/backend/admin/usuarios/5/desactivar");
  });

  it("elimina una cuenta tras confirmar", async () => {
    vi.spyOn(window, "confirm").mockReturnValue(true);
    fetchSimulado
      .mockReturnValueOnce(respuestaJson([CANDIDATA]))
      .mockReturnValueOnce(Promise.resolve(new Response(null, { status: 204 })));
    render(<GestionUsuarios />);

    const fila = (await screen.findByText("Ana Prueba")).closest("li")!;
    fireEvent.click(within(fila).getByRole("button", { name: "Eliminar" }));

    expect(await screen.findByText("Se eliminó la cuenta de Ana Prueba.")).toBeInTheDocument();
    expect(screen.queryByText("Ana Prueba")).not.toBeInTheDocument();
    const [url, init] = fetchSimulado.mock.calls[1];
    expect(url).toBe("/api/backend/admin/usuarios/5");
    expect(init.method).toBe("DELETE");
  });

  it("filtra por rol", async () => {
    fetchSimulado.mockImplementation(() => respuestaJson([]));
    render(<GestionUsuarios />);
    await screen.findByText("No hay cuentas con estos filtros.");

    fireEvent.change(screen.getByLabelText("Rol", { selector: "#filtro-rol" }), {
      target: { value: "reclutador" },
    });

    await waitFor(() =>
      expect(fetchSimulado.mock.calls.at(-1)?.[0]).toBe(
        "/api/backend/admin/usuarios?rol=reclutador",
      ),
    );
  });
});

describe("auditoría", () => {
  it("consulta con filtros y pagina los resultados", async () => {
    const registros = [
      {
        id: 1,
        usuario_id: 3,
        operacion: "consulta",
        fecha: "2026-12-01T12:00:00Z",
        elemento_afectado: "candidato:12",
      },
    ];
    fetchSimulado.mockImplementation(() => respuestaJson({ total: TAMANO_PAGINA + 1, registros }));
    render(<ConsultaAuditoria />);

    expect(await screen.findByText("candidato:12")).toBeInTheDocument();
    expect(screen.getByText(/Página 1 de 2/)).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText("Operación"), { target: { value: "eliminacion" } });
    fireEvent.change(screen.getByLabelText("Elemento"), { target: { value: "candidato:12" } });
    fireEvent.click(screen.getByRole("button", { name: "Filtrar" }));

    await waitFor(() => {
      const url = new URL(fetchSimulado.mock.calls.at(-1)?.[0], "http://local");
      expect(url.searchParams.get("operacion")).toBe("eliminacion");
      expect(url.searchParams.get("elemento")).toBe("candidato:12");
    });

    fireEvent.click(await screen.findByRole("button", { name: "Siguiente" }));
    await waitFor(() => {
      const url = new URL(fetchSimulado.mock.calls.at(-1)?.[0], "http://local");
      expect(url.searchParams.get("desplazamiento")).toBe(String(TAMANO_PAGINA));
    });
  });
});
