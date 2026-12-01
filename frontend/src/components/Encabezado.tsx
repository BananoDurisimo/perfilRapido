"use client";

/** Encabezado de las secciones con sesión: navegación del rol y botón de salir (T19). */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense, useState } from "react";

import { IconoSalir, Marca } from "@/components/iconos";
import { Spinner } from "@/components/ui";
import { cerrarSesion } from "@/lib/api";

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
              "rounded-lg px-3 py-1.5 text-sm font-medium transition-colors duration-150 " +
              (esActivo
                ? "bg-indigo-50 text-indigo-700"
                : "text-slate-600 hover:bg-slate-100 hover:text-slate-900")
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
  const [saliendo, setSaliendo] = useState(false);

  async function salir() {
    setSaliendo(true);
    await cerrarSesion();
    router.replace("/login");
    router.refresh();
  }

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link href="/" className="flex items-center gap-2.5">
          <Marca className="h-8 w-8" />
          <span className="flex flex-col leading-tight">
            <span className="font-semibold text-slate-900">PerfilRápido</span>
            <span className="text-xs text-slate-500">{titulo}</span>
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
          className="inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium text-slate-600 transition-colors hover:bg-slate-100 hover:text-slate-900 disabled:opacity-50"
        >
          {saliendo ? <Spinner /> : <IconoSalir className="h-4 w-4" />}
          {saliendo ? "Saliendo…" : "Cerrar sesión"}
        </button>
      </div>
    </header>
  );
}
