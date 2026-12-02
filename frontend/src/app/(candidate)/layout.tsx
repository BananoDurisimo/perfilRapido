import { Encabezado } from "@/components/Encabezado";
import { T } from "@/components/T";

/** Portal del candidato (T19). El proxy solo deja entrar al rol candidato. */
export default function LayoutCandidato({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Encabezado
        titulo="Portal del candidato"
        enlaces={[
          { href: "/vacantes", texto: "Vacantes" },
          { href: "/postulaciones", texto: "Mis postulaciones" },
          { href: "/perfil", texto: "Mi perfil" },
        ]}
      />
      <div className="relative isolate flex flex-1 flex-col">
        {/* Degradado suave de marca detrás del encabezado de cada página. */}
        <div
          aria-hidden="true"
          className="cuadricula-clara pointer-events-none absolute inset-x-0 top-0 -z-10 h-72 [mask-image:linear-gradient(to_bottom,black,transparent)]"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 top-0 -z-10 h-72 bg-gradient-to-b from-marca-50/80 to-transparent"
        />
        <main className="entrada mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:py-10">
          {children}
        </main>
        <footer className="border-t border-slate-200/70 px-4 py-5 text-center text-xs text-slate-500">
          <T>PerfilRápido · El análisis con IA es un apoyo; la decisión siempre es humana.</T>
        </footer>
      </div>
    </>
  );
}
