"use client";

/** Encabezado de las secciones con sesión: navegación del rol y botón de salir (T19). */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense, useState } from "react";

import { cerrarSesion } from "@/lib/api";

export type EnlaceNavegacion = { href: string; texto: string };

function Enlaces({ enlaces, ruta }: { enlaces: EnlaceNavegacion[]; ruta: string | null }) {
  // El enlace más específico que coincide con la ruta es el activo.
  const activo = enlaces
    .filter((e) => ruta === e.href || (ruta?.startsWith(`${e.href}/`) ?? false))
    .sort((a, b) => b.href.length - a.href.length)[0]?.href;
  return (
    <>
      {enlaces.map((enlace) => (
        <Link
          key={enlace.href}
          href={enlace.href}
          aria-current={enlace.href === activo ? "page" : undefined}
          className={
            enlace.href === activo
              ? "font-medium text-indigo-700 underline underline-offset-4"
              : "text-slate-700 hover:text-indigo-700"
          }
        >
          {enlace.texto}
        </Link>
      ))}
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
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link href="/" className="text-lg font-semibold text-indigo-700">
          PerfilRápido
        </Link>
        <span className="text-sm text-slate-500">{titulo}</span>
        <nav aria-label="Navegación principal" className="flex flex-1 flex-wrap gap-4">
          <Suspense fallback={<Enlaces enlaces={enlaces} ruta={null} />}>
            <EnlacesConRutaActual enlaces={enlaces} />
          </Suspense>
        </nav>
        <button
          type="button"
          onClick={salir}
          disabled={saliendo}
          className="rounded-md border border-slate-300 px-3 py-1.5 text-sm hover:bg-slate-50 disabled:opacity-50"
        >
          {saliendo ? "Saliendo…" : "Cerrar sesión"}
        </button>
      </div>
    </header>
  );
}
