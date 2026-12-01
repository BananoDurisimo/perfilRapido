/**
 * Componentes básicos de formulario y avisos (T20 en adelante).
 *
 * Accesibilidad básica (PROJECT_SPEC.md 13): cada campo tiene etiqueta, los errores se
 * asocian al campo con aria-describedby y los avisos no dependen solo del color.
 */

import type { ComponentProps, ReactNode } from "react";

type PropsCampo = ComponentProps<"input"> & {
  etiqueta: string;
  nombre: string;
  error?: string;
  ayuda?: string;
};

export function Campo({ etiqueta, nombre, error, ayuda, id, ...props }: PropsCampo) {
  // El id puede diferir del nombre cuando hay varios formularios iguales en la página.
  const idCampo = id ?? nombre;
  const idAyuda = ayuda ? `${idCampo}-ayuda` : undefined;
  const idError = error ? `${idCampo}-error` : undefined;
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={idCampo} className="text-sm font-medium text-slate-800">
        {etiqueta}
      </label>
      <input
        id={idCampo}
        name={nombre}
        aria-invalid={error ? true : undefined}
        aria-describedby={[idAyuda, idError].filter(Boolean).join(" ") || undefined}
        className="rounded-md border border-slate-300 px-3 py-2 text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-200 aria-invalid:border-red-600"
        {...props}
      />
      {ayuda && (
        <p id={idAyuda} className="text-xs text-slate-500">
          {ayuda}
        </p>
      )}
      {error && (
        <p id={idError} className="text-sm text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}

type PropsAreaTexto = ComponentProps<"textarea"> & {
  etiqueta: string;
  nombre: string;
  error?: string;
};

export function AreaTexto({ etiqueta, nombre, error, ...props }: PropsAreaTexto) {
  return (
    <div className="flex flex-col gap-1">
      <label htmlFor={nombre} className="text-sm font-medium text-slate-800">
        {etiqueta}
      </label>
      <textarea
        id={nombre}
        name={nombre}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${nombre}-error` : undefined}
        className="min-h-24 rounded-md border border-slate-300 px-3 py-2 text-slate-900 focus:border-indigo-600 focus:outline-none focus:ring-2 focus:ring-indigo-200"
        {...props}
      />
      {error && (
        <p id={`${nombre}-error`} className="text-sm text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}

type Variante = "primario" | "secundario" | "peligro";

const ESTILOS_BOTON: Record<Variante, string> = {
  primario: "bg-indigo-700 text-white hover:bg-indigo-800",
  secundario: "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50",
  peligro: "bg-red-700 text-white hover:bg-red-800",
};

export function Boton({
  variante = "primario",
  className = "",
  ...props
}: ComponentProps<"button"> & { variante?: Variante }) {
  return (
    <button
      className={`rounded-md px-4 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-50 ${ESTILOS_BOTON[variante]} ${className}`}
      {...props}
    />
  );
}

type TipoAviso = "error" | "exito" | "info";

const ESTILOS_AVISO: Record<TipoAviso, { clases: string; prefijo: string }> = {
  error: { clases: "border-red-300 bg-red-50 text-red-900", prefijo: "Error:" },
  exito: { clases: "border-green-300 bg-green-50 text-green-900", prefijo: "Listo:" },
  info: { clases: "border-sky-300 bg-sky-50 text-sky-900", prefijo: "Aviso:" },
};

/** Aviso con texto de prefijo, para no depender solo del color. */
export function Aviso({ tipo = "info", children }: { tipo?: TipoAviso; children: ReactNode }) {
  const estilo = ESTILOS_AVISO[tipo];
  return (
    <div
      role={tipo === "error" ? "alert" : "status"}
      className={`rounded-md border px-3 py-2 text-sm ${estilo.clases}`}
    >
      <span className="font-semibold">{estilo.prefijo}</span> {children}
    </div>
  );
}

export function Titulo({ children }: { children: ReactNode }) {
  return <h1 className="mb-4 text-2xl font-semibold text-slate-900">{children}</h1>;
}

export function Cargando({ texto = "Cargando…" }: { texto?: string }) {
  return (
    <p role="status" className="text-sm text-slate-500">
      {texto}
    </p>
  );
}
