"use client";

/** Encabezado de las secciones con sesión: navegación del rol y botón de salir (T19). */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState } from "react";

import { cerrarSesion } from "@/lib/api";

export type EnlaceNavegacion = { href: string; texto: string };

export function Encabezado({ titulo, enlaces }: { titulo: string; enlaces: EnlaceNavegacion[] }) {
  const ruta = usePathname();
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
          {enlaces.map((enlace) => {
            const activo = ruta === enlace.href || ruta.startsWith(`${enlace.href}/`);
            return (
              <Link
                key={enlace.href}
                href={enlace.href}
                aria-current={activo ? "page" : undefined}
                className={
                  activo
                    ? "font-medium text-indigo-700 underline underline-offset-4"
                    : "text-slate-700 hover:text-indigo-700"
                }
              >
                {enlace.texto}
              </Link>
            );
          })}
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
