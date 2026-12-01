import Link from "next/link";

import { Marca } from "@/components/iconos";

/** Pantallas de acceso: inicio de sesión, registro, verificación y recuperación. */
export default function LayoutAcceso({ children }: { children: React.ReactNode }) {
  return (
    <main className="relative flex flex-1 flex-col items-center justify-center overflow-hidden px-4 py-12">
      {/* Fondo sutil: degradado y un halo suave detrás de la tarjeta. */}
      <div
        aria-hidden="true"
        className="absolute inset-0 -z-10 bg-gradient-to-b from-indigo-50 via-slate-50 to-slate-50"
      />
      <div
        aria-hidden="true"
        className="absolute top-24 left-1/2 -z-10 h-72 w-72 -translate-x-1/2 rounded-full bg-indigo-200/40 blur-3xl"
      />
      <Link href="/" className="entrada mb-6 flex items-center gap-2.5">
        <Marca className="h-10 w-10" />
        <span className="text-2xl font-semibold tracking-tight text-slate-900">PerfilRápido</span>
      </Link>
      <div
        className="entrada w-full max-w-md rounded-2xl border border-slate-200 bg-white p-7 shadow-xl shadow-slate-200/60"
        style={{ "--retraso": "60ms" } as React.CSSProperties}
      >
        {children}
      </div>
      <p className="mt-6 text-center text-xs text-slate-500">
        Sus datos se tratan según la Ley 1581 de 2012.{" "}
        <Link href="/politica-de-datos" className="underline hover:text-slate-700">
          Política de datos
        </Link>
      </p>
    </main>
  );
}
