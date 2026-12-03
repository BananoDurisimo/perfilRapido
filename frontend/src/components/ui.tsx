/**
 * Componentes visuales compartidos.
 *
 * Accesibilidad básica (PROJECT_SPEC.md 13): cada campo tiene etiqueta, los errores se
 * asocian al campo con aria-describedby y los avisos no dependen solo del color (llevan
 * ícono y texto). Las transiciones son cortas y respetan "reducir movimiento".
 */

import Link from "next/link";
import type { ComponentProps, CSSProperties, ReactNode } from "react";

import { IconoAlerta, IconoCheck, IconoFlechaIzquierda, IconoInfo } from "@/components/iconos";
import { T } from "@/components/T";

const ESTILO_CAMPO =
  "min-h-11 rounded-xl border border-slate-300 bg-superficie px-3.5 py-2.5 text-tinta shadow-xs " +
  "transition-[border-color,box-shadow] duration-150 placeholder:text-slate-400 " +
  "hover:border-slate-400 focus:border-marca-600 focus:ring-4 focus:ring-marca-100 " +
  "focus:outline-none aria-invalid:border-red-500 aria-invalid:focus:ring-red-100";

/**
 * Campo compacto para filtros. En el celular ocupa todo el ancho, mide 44 px de alto y usa
 * 16 px de letra (con menos, iOS hace zoom al enfocarlo).
 */
export const ESTILO_FILTRO =
  "min-h-11 w-full min-w-0 rounded-xl border border-slate-300 bg-superficie px-3 py-2 text-base " +
  "text-tinta shadow-xs transition-colors placeholder:text-slate-400 hover:border-slate-400 " +
  "focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none sm:min-h-10 " +
  "sm:w-auto sm:text-sm";

/** Contenedor de filtros: en el celular, dos columnas parejas; en pantallas grandes, en línea. */
export function BarraFiltros({
  className = "",
  ...props
}: ComponentProps<"div"> & { className?: string }) {
  return (
    <div
      className={
        "mb-5 grid grid-cols-2 items-end gap-3 rounded-2xl border border-slate-200/80 " +
        `bg-superficie p-4 sm:flex sm:flex-wrap ${className}`
      }
      {...props}
    />
  );
}

/**
 * Lista desplegable de un filtro o formulario, con su etiqueta. El ancho mínimo evita que
 * los filtros se muevan al cambiar de idioma.
 */
export function Seleccion({
  etiqueta,
  id,
  className = "",
  completo = false,
  ...props
}: ComponentProps<"select"> & { etiqueta: string; id: string; completo?: boolean }) {
  return (
    <div className={`flex min-w-0 flex-col gap-1.5 only:col-span-full ${className}`}>
      <label htmlFor={id} className="text-sm font-medium text-slate-700">
        {etiqueta}
      </label>
      <select
        id={id}
        className={`${ESTILO_FILTRO} cursor-pointer ${completo ? "sm:w-full" : "sm:min-w-52"}`}
        {...props}
      />
    </div>
  );
}

const ESTILO_VOLVER =
  "group inline-flex min-h-11 items-center gap-1.5 self-start text-sm font-medium " +
  "text-slate-600 transition-colors hover:text-enlace sm:min-h-8";

/** Retroceder: enlace si tiene destino (`href`) o botón si solo cambia la pantalla. */
export function Volver({
  href,
  onClick,
  className = "",
  children,
}: {
  href?: string;
  onClick?: () => void;
  className?: string;
  children: ReactNode;
}) {
  const contenido = (
    <>
      <IconoFlechaIzquierda className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
      {children}
    </>
  );
  return href ? (
    <Link href={href} className={`${ESTILO_VOLVER} ${className}`}>
      {contenido}
    </Link>
  ) : (
    <button type="button" onClick={onClick} className={`${ESTILO_VOLVER} ${className}`}>
      {contenido}
    </button>
  );
}

type PropsCampo = ComponentProps<"input"> & {
  etiqueta: string;
  nombre: string;
  error?: string;
  ayuda?: string;
};

export function Campo({
  etiqueta,
  nombre,
  error,
  ayuda,
  id,
  className = "",
  ...props
}: PropsCampo) {
  // El id puede diferir del nombre cuando hay varios formularios iguales en la página.
  const idCampo = id ?? nombre;
  const idAyuda = ayuda ? `${idCampo}-ayuda` : undefined;
  const idError = error ? `${idCampo}-error` : undefined;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={idCampo} className="text-sm font-medium text-slate-700">
        {etiqueta}
      </label>
      <input
        id={idCampo}
        name={nombre}
        aria-invalid={error ? true : undefined}
        aria-describedby={[idAyuda, idError].filter(Boolean).join(" ") || undefined}
        className={`${ESTILO_CAMPO} ${className}`}
        {...props}
      />
      {ayuda && (
        <p id={idAyuda} className="text-xs text-slate-500">
          {ayuda}
        </p>
      )}
      {error && (
        <p id={idError} className="animate-aparecer-suave text-sm text-red-700">
          <T>{error}</T>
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
    <div className="flex flex-col gap-1.5">
      <label htmlFor={nombre} className="text-sm font-medium text-slate-700">
        {etiqueta}
      </label>
      <textarea
        id={nombre}
        name={nombre}
        aria-invalid={error ? true : undefined}
        aria-describedby={error ? `${nombre}-error` : undefined}
        className={`min-h-24 ${ESTILO_CAMPO}`}
        {...props}
      />
      {error && (
        <p id={`${nombre}-error`} className="animate-aparecer-suave text-sm text-red-700">
          <T>{error}</T>
        </p>
      )}
    </div>
  );
}

type Variante = "primario" | "secundario" | "peligro" | "fantasma";

const ESTILOS_BOTON: Record<Variante, string> = {
  primario:
    "bg-marca-700 text-white shadow-sm shadow-marca-900/20 hover:bg-marca-800 " +
    "hover:shadow-md hover:shadow-marca-900/20 active:bg-marca-900",
  secundario:
    "border border-slate-300 bg-superficie text-slate-700 shadow-xs hover:border-marca-300 " +
    "hover:bg-marca-50 hover:text-enlace-fuerte",
  peligro:
    "border border-red-200 bg-superficie text-red-700 shadow-xs hover:border-red-600 " +
    "hover:bg-red-600 hover:text-white",
  fantasma: "text-slate-600 hover:bg-slate-100 hover:text-tinta",
};

export function Boton({
  variante = "primario",
  className = "",
  children,
  ...props
}: ComponentProps<"button"> & { variante?: Variante }) {
  return (
    <button
      className={
        "inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm sm:min-h-10 " +
        "font-semibold transition-all duration-200 active:scale-[0.98] " +
        "disabled:pointer-events-none disabled:opacity-50 " +
        `${ESTILOS_BOTON[variante]} ${className}`
      }
      {...props}
    >
      {children}
    </button>
  );
}

/** Indicador circular de carga (decorativo). */
export function Spinner({ className = "h-4 w-4" }: { className?: string }) {
  return (
    <span
      aria-hidden="true"
      className={`inline-block animate-girar rounded-full border-2 border-current border-r-transparent ${className}`}
    />
  );
}

type TipoAviso = "error" | "exito" | "info";

const ESTILOS_AVISO: Record<
  TipoAviso,
  { clases: string; prefijo: string; Icono: typeof IconoInfo }
> = {
  error: { clases: "border-red-200 bg-red-50 text-red-800", prefijo: "Error:", Icono: IconoAlerta },
  exito: {
    clases: "border-emerald-200 bg-emerald-50 text-emerald-800",
    prefijo: "Listo:",
    Icono: IconoCheck,
  },
  info: {
    clases: "border-marca-200 bg-marca-50 text-enlace-fuerte",
    prefijo: "Aviso:",
    Icono: IconoInfo,
  },
};

/** Aviso con ícono y texto de prefijo, para no depender solo del color. */
export function Aviso({ tipo = "info", children }: { tipo?: TipoAviso; children: ReactNode }) {
  const { clases, prefijo, Icono } = ESTILOS_AVISO[tipo];
  return (
    <div
      role={tipo === "error" ? "alert" : "status"}
      className={`flex animate-aparecer items-start gap-2.5 rounded-xl border px-4 py-3 text-sm leading-relaxed ${clases}`}
    >
      <Icono className="mt-0.5 h-4 w-4 shrink-0" />
      <div>
        <span className="font-semibold">
          <T>{prefijo}</T>
        </span>{" "}
        {typeof children === "string" ? <T>{children}</T> : children}
      </div>
    </div>
  );
}

export function Titulo({
  children,
  descripcion,
}: {
  children: ReactNode;
  descripcion?: ReactNode;
}) {
  return (
    <div className="mb-7">
      <h1 className="text-2xl font-semibold text-tinta sm:text-[1.75rem]">{children}</h1>
      {descripcion && (
        <p className="mt-1.5 max-w-2xl text-sm leading-relaxed text-slate-600">{descripcion}</p>
      )}
    </div>
  );
}

export function Cargando({ texto = "Cargando…" }: { texto?: string }) {
  return (
    <p role="status" className="flex items-center gap-2 text-sm text-slate-500">
      <Spinner />
      <T>{texto}</T>
    </p>
  );
}

/** Bloques de carga con forma de tarjetas, mientras llegan los datos. */
export function Esqueleto({ filas = 3 }: { filas?: number }) {
  return (
    <div role="status" className="flex flex-col gap-3">
      <span className="sr-only">
        <T>Cargando…</T>
      </span>
      {Array.from({ length: filas }, (_, i) => (
        <div key={i} className="rounded-2xl border border-slate-200/80 bg-superficie p-5">
          <div className="esqueleto h-4 w-1/3" />
          <div className="esqueleto mt-3 h-3 w-full" />
          <div className="esqueleto mt-2 h-3 w-2/3" />
        </div>
      ))}
    </div>
  );
}

/** Tarjeta blanca con borde suave. `interactiva` agrega elevación al pasar el mouse. */
export function Tarjeta({
  className = "",
  interactiva = false,
  retraso,
  ...props
}: ComponentProps<"div"> & { interactiva?: boolean; retraso?: number }) {
  return (
    <div
      className={
        "entrada rounded-2xl border border-slate-200/80 bg-superficie p-5 " +
        "shadow-[0_1px_2px_rgb(15_42_61/0.04)] " +
        (interactiva
          ? "transition-all duration-200 hover:-translate-y-0.5 hover:border-marca-200 " +
            "hover:shadow-lg hover:shadow-marca-900/[0.06] "
          : "") +
        className
      }
      style={retraso ? ({ "--retraso": `${retraso}ms` } as CSSProperties) : undefined}
      {...props}
    />
  );
}

type TonoInsignia = "gris" | "marca" | "verde" | "ambar" | "rojo" | "azul";

const ESTILOS_INSIGNIA: Record<TonoInsignia, string> = {
  gris: "bg-slate-100 text-slate-700 ring-slate-200",
  marca: "bg-marca-50 text-enlace ring-marca-200",
  verde: "bg-emerald-50 text-emerald-700 ring-emerald-200",
  ambar: "bg-amber-50 text-amber-800 ring-amber-200",
  rojo: "bg-red-50 text-red-700 ring-red-200",
  azul: "bg-sky-50 text-sky-700 ring-sky-200",
};

/** Etiqueta pequeña con texto (el color solo refuerza). */
export function Insignia({
  tono = "gris",
  children,
}: {
  tono?: TonoInsignia;
  children: ReactNode;
}) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset ${ESTILOS_INSIGNIA[tono]}`}
    >
      {children}
    </span>
  );
}

/** Mensaje para listas vacías, con ícono. */
export function EstadoVacio({ icono, children }: { icono: ReactNode; children: ReactNode }) {
  return (
    <div className="flex animate-aparecer flex-col items-center gap-3 rounded-2xl border border-dashed border-slate-300 bg-superficie/70 px-6 py-12 text-center text-slate-600">
      <span className="rounded-2xl bg-marca-50 p-3.5 text-enlace ring-1 ring-marca-100">
        {icono}
      </span>
      <div className="text-sm">{children}</div>
    </div>
  );
}
