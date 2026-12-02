import { act, fireEvent, render, screen } from "@testing-library/react";
import { Activity } from "react";
import { describe, expect, it } from "vitest";

import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";

function Boton() {
  const [enviando, setEnviando] = useEstadoDeEnvio(false);
  return (
    <button type="button" onClick={() => setEnviando(true)}>
      {enviando ? "Ingresando…" : "Ingresar"}
    </button>
  );
}

function Pantalla({ visible }: { visible: boolean }) {
  return (
    <Activity mode={visible ? "visible" : "hidden"}>
      <Boton />
    </Activity>
  );
}

describe("useEstadoDeEnvio", () => {
  it("vuelve al estado inicial al regresar a una pantalla conservada", () => {
    const { rerender } = render(<Pantalla visible />);
    fireEvent.click(screen.getByRole("button"));
    expect(screen.getByRole("button", { hidden: true })).toHaveTextContent("Ingresando…");

    // Navegar a otra ruta oculta la pantalla; pulsar "Atrás" la vuelve a mostrar.
    rerender(<Pantalla visible={false} />);
    rerender(<Pantalla visible />);

    expect(screen.getByRole("button")).toHaveTextContent("Ingresar");
  });

  it("vuelve al estado inicial si el navegador restaura la página desde su caché", () => {
    render(<Boton />);
    fireEvent.click(screen.getByRole("button"));
    expect(screen.getByRole("button")).toHaveTextContent("Ingresando…");

    act(() => {
      const evento = new Event("pageshow") as PageTransitionEvent;
      Object.defineProperty(evento, "persisted", { value: true });
      window.dispatchEvent(evento);
    });

    expect(screen.getByRole("button")).toHaveTextContent("Ingresar");
  });
});
