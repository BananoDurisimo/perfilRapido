"use client";

/** Encabezado de las secciones con sesión: navegación del rol y botón de salir (T19). */

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense } from "react";

import { BotonIdioma } from "@/components/BotonIdioma";
import { BotonTema } from "@/components/BotonTema";
import { IconoSalir, Marca } from "@/components/iconos";
import { Spinner } from "@/components/ui";
import { cerrarSesion } from "@/lib/api";
import { useEstadoDeEnvio } from "@/lib/useEstadoDeEnvio";
import { useTexto } from "@/lib/useTexto";

export type EnlaceNavegacion = { href: string; texto: string };

function Enlaces({ enlaces, ruta }: { enlaces: EnlaceNavegacion[]; ruta: string | null }) {
  const t = useTexto();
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
              "inline-flex min-h-11 flex-auto items-center justify-center rounded-xl px-3 text-sm " +
              "font-semibold whitespace-nowrap sm:min-h-10 sm:flex-none sm:px-3.5 " +
              "transition-colors duration-200 " +
              (esActivo
                ? "bg-marca-50 text-enlace-fuerte ring-1 ring-marca-200/70"
                : "text-slate-600 hover:bg-slate-100 hover:text-tinta")
            }
          >
            {t(enlace.texto)}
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
  const t = useTexto();
  const router = useRouter();
  const [saliendo, setSaliendo] = useEstadoDeEnvio(false);

  async function salir() {
    setSaliendo(true);
    await cerrarSesion();
    router.replace("/login");
    router.refresh();
  }

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 bg-superficie/85 backdrop-blur-lg">
      {/* Franja de marca muy fina en el borde superior. */}
      <div
        aria-hidden="true"
        className="h-0.5 bg-gradient-to-r from-marca-500 via-marca-700 to-emerald-500"
      />
      {/* Celular: marca y acciones arriba, secciones en una segunda fila. */}
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-1.5 px-4 py-2 sm:py-2.5">
        <Link href="/" className="flex min-w-0 flex-1 items-center gap-2.5 rounded-xl md:flex-none">
          <Marca className="h-9 w-9 shrink-0" />
          <span className="flex min-w-0 flex-col leading-tight">
            <span className="font-titulos text-[0.95rem] font-semibold text-tinta truncate">
              PerfilRápido
            </span>
            <span className="truncate text-xs font-medium text-enlace">{t(titulo)}</span>
          </span>
        </Link>
        <nav
          aria-label={t("Navegación principal")}
          className="sin-barra order-last -mx-4 flex w-[calc(100%+2rem)] gap-1 overflow-x-auto px-4 py-0.5 md:order-none md:mx-0 md:w-auto md:flex-1 md:px-0"
        >
          <Suspense fallback={<Enlaces enlaces={enlaces} ruta={null} />}>
            <EnlacesConRutaActual enlaces={enlaces} />
          </Suspense>
        </nav>
        <div className="flex items-center gap-2">
          <BotonIdioma />
          <BotonTema />
          <button
            type="button"
            onClick={salir}
            disabled={saliendo}
            className="inline-flex min-h-11 min-w-11 items-center justify-center gap-2 rounded-xl border border-slate-200 bg-superficie text-sm font-semibold text-slate-600 transition-colors duration-200 hover:border-red-200 hover:bg-red-50 hover:text-red-700 disabled:opacity-50 sm:min-h-10 sm:px-3.5"
          >
            {saliendo ? <Spinner /> : <IconoSalir className="h-4 w-4" />}
            {/* En el celular solo se ve el ícono; el texto queda para lectores de pantalla. */}
            <span className="sr-only sm:not-sr-only">
              {saliendo ? t("Saliendo…") : t("Cerrar sesión")}
            </span>
          </button>
        </div>
      </div>
    </header>
  );
}
