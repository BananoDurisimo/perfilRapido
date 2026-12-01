import Link from "next/link";

import {
  IconoChispa,
  IconoDocumento,
  IconoEscudo,
  IconoFlecha,
  IconoMaletin,
  Marca,
} from "@/components/iconos";

const CARACTERISTICAS = [
  {
    Icono: IconoDocumento,
    titulo: "Para candidatos",
    texto:
      "Cree su cuenta, cargue su hoja de vida y postúlese a vacantes. Vea el estado de cada postulación en un solo lugar.",
  },
  {
    Icono: IconoMaletin,
    titulo: "Para reclutadores",
    texto:
      "Publique vacantes y revise cada postulación con un análisis explicado. La decisión siempre es suya.",
  },
  {
    Icono: IconoEscudo,
    titulo: "Privacidad primero",
    texto:
      "El análisis usa el perfil anonimizado, sin datos de contacto ni atributos protegidos, conforme a la Ley 1581.",
  },
];

/** Página de inicio: presentación y acceso para candidatos y para el equipo de selección. */
export default function HomePage() {
  return (
    <div className="flex flex-1 flex-col">
      <header className="mx-auto flex w-full max-w-6xl items-center justify-between px-4 py-5">
        <span className="flex items-center gap-2.5">
          <Marca className="h-9 w-9" />
          <span className="text-lg font-semibold tracking-tight">PerfilRápido</span>
        </span>
        <Link
          href="/login"
          className="rounded-lg px-3 py-1.5 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-100"
        >
          Iniciar sesión
        </Link>
      </header>

      <main className="relative flex-1 overflow-hidden">
        <div
          aria-hidden="true"
          className="absolute inset-x-0 top-0 -z-10 h-[32rem] bg-gradient-to-b from-indigo-50 to-transparent"
        />
        <div
          aria-hidden="true"
          className="absolute top-10 left-1/2 -z-10 h-80 w-[40rem] -translate-x-1/2 rounded-full bg-indigo-200/30 blur-3xl"
        />

        <section className="mx-auto flex max-w-3xl flex-col items-center px-4 pt-16 pb-14 text-center">
          <span className="entrada inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-white px-3 py-1 text-xs font-medium text-indigo-700 shadow-xs">
            <IconoChispa className="h-3.5 w-3.5" />
            Análisis con IA, decisión humana
          </span>
          <h1
            className="entrada mt-5 text-4xl font-semibold tracking-tight text-slate-900 sm:text-5xl"
            style={{ "--retraso": "60ms" } as React.CSSProperties}
          >
            PerfilRápido
          </h1>
          <p
            className="entrada mt-5 max-w-xl text-lg leading-relaxed text-slate-600"
            style={{ "--retraso": "120ms" } as React.CSSProperties}
          >
            Postúlate a vacantes con tu hoja de vida. El reclutador revisa cada postulación con un
            análisis anonimizado y explicado; la decisión siempre es humana.
          </p>
          <div
            className="entrada mt-8 flex flex-wrap justify-center gap-3"
            style={{ "--retraso": "180ms" } as React.CSSProperties}
          >
            <Link
              href="/registro"
              className="group inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 font-medium text-white shadow-sm transition-all hover:bg-indigo-700 hover:shadow-md"
            >
              Crear cuenta de candidato
              <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
            <Link
              href="/login"
              className="rounded-lg border border-slate-300 bg-white px-5 py-2.5 font-medium text-slate-800 shadow-xs transition-colors hover:border-slate-400 hover:bg-slate-50"
            >
              Iniciar sesión
            </Link>
          </div>
        </section>

        <section
          aria-label="Características"
          className="mx-auto grid max-w-5xl gap-4 px-4 pb-20 md:grid-cols-3"
        >
          {CARACTERISTICAS.map(({ Icono, titulo, texto }, i) => (
            <article
              key={titulo}
              className="entrada rounded-xl border border-slate-200 bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md"
              style={{ "--retraso": `${240 + i * 80}ms` } as React.CSSProperties}
            >
              <span className="inline-flex rounded-lg bg-indigo-50 p-2.5 text-indigo-600">
                <Icono />
              </span>
              <h2 className="mt-4 font-semibold text-slate-900">{titulo}</h2>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{texto}</p>
            </article>
          ))}
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-5 text-xs text-slate-500">
          <span>© PerfilRápido. Apoyo a la selección con decisión humana.</span>
          <Link href="/politica-de-datos" className="hover:text-slate-700 hover:underline">
            Política de tratamiento de datos
          </Link>
        </div>
      </footer>
    </div>
  );
}
