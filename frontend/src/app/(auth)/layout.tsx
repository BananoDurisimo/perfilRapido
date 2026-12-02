"use client";

import Link from "next/link";

import { BotonIdioma } from "@/components/BotonIdioma";
import { BotonTema } from "@/components/BotonTema";
import { IconoCheck, Marca } from "@/components/iconos";
import { useTexto } from "@/lib/useTexto";

const VENTAJAS = [
  "Cargue su hoja de vida una vez y postúlese en segundos.",
  "Análisis anonimizado: sin datos de contacto ni atributos protegidos.",
  "Cada decisión la toma una persona, nunca el sistema.",
];

/**
 * Pantallas de acceso: inicio de sesión, registro, verificación y recuperación.
 *
 * En pantallas grandes se divide en dos: a la izquierda un panel de marca y a la
 * derecha el formulario. En móviles solo se muestra el formulario.
 */
export default function LayoutAcceso({ children }: { children: React.ReactNode }) {
  const t = useTexto();
  return (
    <div className="grid flex-1 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
      <aside className="cuadricula panel-marca relative hidden overflow-hidden bg-gradient-to-br from-marca-950 via-marca-900 to-marca-700 text-white lg:flex lg:flex-col lg:justify-between lg:p-12">
        <div
          aria-hidden="true"
          className="absolute -top-24 -right-24 h-80 w-80 rounded-full bg-marca-400/25 blur-3xl"
        />
        <div
          aria-hidden="true"
          className="absolute -bottom-32 -left-16 h-80 w-80 rounded-full bg-emerald-400/15 blur-3xl"
        />
        <Link href="/" className="relative flex items-center gap-3 self-start rounded-xl">
          <Marca className="h-10 w-10" />
          <span className="font-titulos text-xl font-semibold">PerfilRápido</span>
        </Link>
        <div className="relative max-w-md">
          <p className="font-titulos text-3xl leading-tight font-semibold">
            {t("Selección más rápida, justa y explicada.")}
          </p>
          <ul className="mt-8 flex flex-col gap-4">
            {VENTAJAS.map((ventaja, i) => (
              <li
                key={ventaja}
                className="entrada flex items-start gap-3 text-marca-100"
                style={{ "--retraso": `${150 + i * 90}ms` } as React.CSSProperties}
              >
                <span className="mt-0.5 rounded-full bg-emerald-400/20 p-1 text-emerald-300 ring-1 ring-emerald-300/30">
                  <IconoCheck className="h-3.5 w-3.5" />
                </span>
                {t(ventaja)}
              </li>
            ))}
          </ul>
        </div>
        <p className="relative text-xs text-marca-200/80">
          {t("Tratamiento de datos conforme a la Ley 1581 de 2012.")}
        </p>
      </aside>

      <main className="relative isolate flex min-w-0 flex-col items-center justify-center px-4 pt-20 pb-10 sm:px-8">
        <div className="absolute top-4 right-4 flex gap-2">
          <BotonIdioma />
          <BotonTema />
        </div>
        <div
          aria-hidden="true"
          className="absolute inset-x-0 top-0 -z-10 h-80 bg-gradient-to-b from-marca-50 to-transparent lg:hidden"
        />
        <Link href="/" className="entrada mb-6 flex items-center gap-2.5 rounded-xl lg:hidden">
          <Marca className="h-10 w-10" />
          <span className="font-titulos text-2xl font-semibold text-tinta">PerfilRápido</span>
        </Link>
        <div
          className="entrada w-full max-w-md rounded-3xl border border-slate-200/80 bg-superficie p-5 shadow-xl shadow-marca-900/[0.06] sm:p-8"
          style={{ "--retraso": "60ms" } as React.CSSProperties}
        >
          {children}
        </div>
        <p className="mt-6 text-center text-xs text-slate-500">
          {t("Sus datos se tratan según la Ley 1581 de 2012.")}{" "}
          <Link
            href="/politica-de-datos"
            className="font-medium text-enlace underline-offset-2 hover:underline"
          >
            {t("Política de datos")}
          </Link>
        </p>
      </main>
    </div>
  );
}
