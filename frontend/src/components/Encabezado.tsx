"use client";

/** Encabezado de las secciones con sesión: navegación del rol y botón de salir (T19). */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense } from "react";

import { IconoSalir, Marca } from "@/components/iconos";
import { Spinner } from "@/components/ui";
import { cerrarSesion } from "@/lib/api";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";

export type EnlaceNavegacion = { href: string; texto: string };

function Enlaces({ enlaces, ruta }: { enlaces: EnlaceNavegacion[]; ruta: string | null }) {
  // El enlace más específico que coincide con la ruta es el activo.
  const activo = enlaces
    .filter((e) => ruta === e.href || (ruta?.startsWith(`${e.href}/`) ?? false))
    .sort((a, b) => b.href.length - a.href.length)[0]?.href;
  return (
    <>
      {enlaces.map((enlace) => {
        const esActivo = enlace.href === activo;
        return (
          <Link
            key={enlace.href}
            href={enlace.href}
            aria-current={esActivo ? "page" : undefined}
            className={
              "inline-flex min-h-10 items-center rounded-xl px-3.5 text-sm font-semibold " +
              "transition-colors duration-200 " +
              (esActivo
                ? "bg-marca-50 text-marca-800 ring-1 ring-marca-200/70"
                : "text-slate-600 hover:bg-slate-100 hover:text-tinta")
            }
          >
            {enlace.texto}
          </Link>
        );
      })}
    </>
  );
}

/** Lee la URL dentro de Suspense (requisito de Cache Components en rutas dinámicas). */
function EnlacesConRutaActual({ enlaces }: { enlaces: EnlaceNavegacion[] }) {
  return <Enlaces enlaces={enlaces} ruta={usePathname()} />;
}

export function Encabezado({ titulo, enlaces }: { titulo: string; enlaces: EnlaceNavegacion[] }) {
  const router = useRouter();
  const [saliendo, setSaliendo] = useEstadoDeEnvio(false);

  async function salir() {
    setSaliendo(true);
    await cerrarSesion();
    router.replace("/login");
    router.refresh();
  }

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 bg-white/85 backdrop-blur-lg">
      {/* Franja de marca muy fina en el borde superior. */}
      <div
        aria-hidden="true"
        className="h-0.5 bg-gradient-to-r from-marca-500 via-marca-700 to-emerald-500"
      />
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-2.5">
        <Link href="/" className="flex items-center gap-2.5 rounded-xl">
          <Marca className="h-9 w-9" />
          <span className="flex flex-col leading-tight">
            <span className="font-titulos text-[0.95rem] font-semibold text-tinta">
              PerfilRápido
            </span>
            <span className="text-xs font-medium text-marca-700">{titulo}</span>
          </span>
        </Link>
        <nav aria-label="Navegación principal" className="flex flex-1 flex-wrap gap-1">
          <Suspense fallback={<Enlaces enlaces={enlaces} ruta={null} />}>
            <EnlacesConRutaActual enlaces={enlaces} />
          </Suspense>
        </nav>
        <button
          type="button"
          onClick={salir}
          disabled={saliendo}
          className="inline-flex min-h-10 items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 text-sm font-semibold text-slate-600 transition-colors duration-200 hover:border-red-200 hover:bg-red-50 hover:text-red-700 disabled:opacity-50"
        >
          {saliendo ? <Spinner /> : <IconoSalir className="h-4 w-4" />}
          {saliendo ? "Saliendo…" : "Cerrar sesión"}
        </button>
      </div>
    </header>
  );
}
