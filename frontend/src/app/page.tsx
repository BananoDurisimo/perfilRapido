import Link from "next/link";

/** Página de inicio: acceso para candidatos y para el equipo de selección. */
export default function HomePage() {
  return (
    <main className="flex flex-1 flex-col items-center justify-center gap-6 bg-slate-50 p-8 text-center">
      <h1 className="text-4xl font-semibold text-indigo-700">PerfilRápido</h1>
      <p className="max-w-xl text-lg text-slate-700">
        Postúlate a vacantes con tu hoja de vida. El reclutador revisa cada postulación con un
        análisis anonimizado y explicado; la decisión siempre es humana.
      </p>
      <div className="flex flex-wrap justify-center gap-3">
        <Link
          href="/registro"
          className="rounded-md bg-indigo-700 px-5 py-2.5 font-medium text-white hover:bg-indigo-800"
        >
          Crear cuenta de candidato
        </Link>
        <Link
          href="/login"
          className="rounded-md border border-slate-300 bg-white px-5 py-2.5 font-medium text-slate-800 hover:bg-slate-100"
        >
          Iniciar sesión
        </Link>
      </div>
    </main>
  );
}
