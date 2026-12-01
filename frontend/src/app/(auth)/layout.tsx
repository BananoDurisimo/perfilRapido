import Link from "next/link";

/** Pantallas de acceso: inicio de sesión, registro, verificación y recuperación. */
export default function LayoutAcceso({ children }: { children: React.ReactNode }) {
  return (
    <main className="flex flex-1 flex-col items-center justify-center bg-slate-50 px-4 py-10">
      <Link href="/" className="mb-6 text-2xl font-semibold text-indigo-700">
        PerfilRápido
      </Link>
      <div className="w-full max-w-md rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        {children}
      </div>
    </main>
  );
}
