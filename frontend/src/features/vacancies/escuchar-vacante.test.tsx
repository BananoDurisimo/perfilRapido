/** Pruebas de la lectura en voz alta de una vacante (RF-07). */

import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { FichaVacante } from "@/features/vacancies/components/FichaVacante";
import type { Vacante } from "@/lib/esquemas";
import { elegirVoz, enFragmentos, fragmentosDeVacante } from "@/lib/lectura";

const VACANTE: Vacante = {
  id: 7,
  cargo: "Analista de datos",
  descripcion: "Análisis comercial.\n\n• Crear tableros.",
  formacion_requerida: null,
  experiencia_requerida: "2 años",
  salario: "$3.500.000 mensuales",
  tipo_contrato: "termino_indefinido",
  jornada: "tiempo_completo",
  modalidad: null,
  estado: "publicada",
  fecha_creacion: "2026-12-01T12:00:00Z",
  requisitos: [
    { habilidad: "SQL", nivel: "avanzado" },
    { habilidad: "Excel", nivel: null },
  ],
};

const voz = (lang: string, localService = true) =>
  ({ lang, localService, name: lang }) as SpeechSynthesisVoice;

class LocucionSimulada {
  voice: SpeechSynthesisVoice | null = null;
  lang = "";
  onend: (() => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(readonly text: string) {}
}

let dichas: LocucionSimulada[];
let voces: SpeechSynthesisVoice[];
const sintesis = {
  getVoices: () => voces,
  speak: (l: LocucionSimulada) => dichas.push(l),
  cancel: vi.fn(),
};

const ultima = () => dichas[dichas.length - 1];
const boton = (name: string) => screen.getByRole("button", { name });
const terminarTodo = () => {
  for (let i = 0; i < 50 && screen.queryByRole("button", { name: "Pausar lectura" }); i++) {
    act(() => ultima().onend?.());
  }
};

beforeEach(() => {
  dichas = [];
  voces = [voz("es-CO")];
  sintesis.cancel.mockClear();
  vi.stubGlobal("speechSynthesis", sintesis);
  vi.stubGlobal("SpeechSynthesisUtterance", LocucionSimulada);
});

afterEach(() => {
  cleanup(); // Antes de quitar la voz simulada: al salir se cancela la lectura.
  vi.useRealTimers();
  vi.unstubAllGlobals();
  document.documentElement.lang = "es";
});

describe("textos de la lectura", () => {
  it("lee toda la vacante en orden y omite lo que no tiene", () => {
    const texto = fragmentosDeVacante(VACANTE, "es").join(" ");

    expect(texto).toMatch(/^Cargo: Analista de datos Salario: \$3\.500\.000 mensuales/);
    expect(texto).toContain("Tiempo completo");
    expect(texto).toContain("Análisis comercial. Crear tableros.");
    expect(texto).toContain("SQL (avanzado), Excel");
    expect(texto).toContain("Experiencia requerida: 2 años");
    expect(texto).toContain("Debe tener su hoja de vida cargada");
    expect(texto).not.toMatch(/Modalidad|Formación requerida|No especificad|null|termino_/);
  });

  it("en inglés lee la traducción, y sin traducción conserva el texto en español", () => {
    const textos = { cargo: "Data analyst", descripcion: "Business analysis.", requisitos: [] };
    const traducida = { ...VACANTE, traducciones: { en: textos } } as unknown as Vacante;

    expect(fragmentosDeVacante(traducida, "en")).toContain("Position: Data analyst");
    expect(fragmentosDeVacante(VACANTE, "en")).toContain("Cargo: Analista de datos");
  });

  it("parte los textos largos sin cortar cifras ni perder palabras", () => {
    const largo = Array.from({ length: 120 }, (_, i) => `palabra${i}`).join(" ");
    const partes = enFragmentos(largo);

    expect(partes.length).toBeGreaterThan(1);
    expect(partes.every((p) => p.length <= 220)).toBe(true);
    expect(partes.join(" ")).toBe(largo);
    expect(enFragmentos("Paga $3.500.000 al mes.")).toEqual(["Paga $3.500.000 al mes."]);
  });

  it("solo usa voces del dispositivo: las remotas envían el texto a otro servidor", () => {
    expect(elegirVoz([voz("es-CO", false)], "es")).toBeNull();
    expect(elegirVoz([voz("es-ES"), voz("es_MX"), voz("en-US")], "es")?.lang).toBe("es_MX");
    expect(elegirVoz([voz("es-CO")], "en")).toBeNull();
  });
});

describe("controles de la lectura", () => {
  it("lee, pausa, continúa donde iba y al terminar sigue disponible Postularme", () => {
    render(<FichaVacante vacante={VACANTE} />);
    expect(dichas).toHaveLength(0);

    const principal = boton("Escuchar toda la vacante");
    principal.focus();
    fireEvent.click(principal);
    expect(ultima().text).toBe("Cargo: Analista de datos");
    expect(ultima().voice?.lang).toBe("es-CO");

    act(() => ultima().onend?.());
    expect(ultima().text).toBe("Salario: $3.500.000 mensuales");

    const interrumpida = ultima();
    fireEvent.click(boton("Pausar lectura"));
    expect(sintesis.cancel).toHaveBeenCalledTimes(1);
    expect(screen.getByText("Lectura en pausa.")).toBeInTheDocument();
    act(() => interrumpida.onend?.()); // El aviso tardío de la cancelada no avanza.
    expect(dichas).toHaveLength(2);

    fireEvent.click(boton("Continuar lectura"));
    expect(ultima().text).toBe("Salario: $3.500.000 mensuales");
    expect(document.activeElement).toBe(principal);

    terminarTodo();
    expect(screen.getByText(/Terminó la lectura/)).toBeInTheDocument();
    expect(boton("Postularme")).toBeEnabled();

    fireEvent.click(boton("Volver a escuchar"));
    expect(ultima().text).toBe("Cargo: Analista de datos");
  });

  it("vuelve al inicio y se detiene sin perder el foco", async () => {
    vi.useFakeTimers();
    render(<FichaVacante vacante={VACANTE} />);
    fireEvent.click(boton("Escuchar toda la vacante"));
    act(() => ultima().onend?.());

    fireEvent.click(boton("Desde el inicio"));
    await act(() => vi.advanceTimersByTimeAsync(100));
    expect(dichas.map((l) => l.text)).toEqual([
      "Cargo: Analista de datos",
      "Salario: $3.500.000 mensuales",
      "Cargo: Analista de datos",
    ]);

    boton("Detener lectura").focus();
    fireEvent.click(boton("Detener lectura"));
    expect(screen.queryByRole("button", { name: "Detener lectura" })).not.toBeInTheDocument();
    expect(document.activeElement).toBe(boton("Escuchar toda la vacante"));
  });

  it("se calla al salir y solo lee una vacante a la vez", () => {
    const { unmount } = render(
      <>
        <FichaVacante vacante={VACANTE} />
        <FichaVacante vacante={{ ...VACANTE, id: 8, cargo: "Diseñadora" }} />
      </>,
    );
    fireEvent.click(screen.getAllByRole("button", { name: "Escuchar toda la vacante" })[0]);
    fireEvent.click(boton("Escuchar toda la vacante"));

    expect(screen.getAllByRole("button", { name: "Pausar lectura" })).toHaveLength(1);
    expect(ultima().text).toBe("Cargo: Diseñadora");

    sintesis.cancel.mockClear();
    unmount();
    expect(sintesis.cancel).toHaveBeenCalled();
  });

  it("informa si el navegador no lo admite, si no hay voz o si falla", async () => {
    vi.useFakeTimers();
    voces = [voz("es-CO", false)];
    const { unmount } = render(<FichaVacante vacante={VACANTE} />);
    fireEvent.click(boton("Escuchar toda la vacante"));
    await act(() => vi.advanceTimersByTimeAsync(2000));
    expect(screen.getByRole("alert")).toHaveTextContent("no tiene una voz en español");
    expect(dichas).toHaveLength(0);

    voces = [voz("es-CO")];
    fireEvent.click(boton("Escuchar toda la vacante"));
    act(() => ultima().onerror?.());
    expect(screen.getByRole("alert")).toHaveTextContent("No se pudo reproducir la lectura");
    unmount();

    vi.unstubAllGlobals();
    render(<FichaVacante vacante={VACANTE} />);
    expect(screen.getByText("Su navegador no admite la lectura en voz alta.")).toBeInTheDocument();
    expect(boton("Postularme")).toBeEnabled();
  });
});
