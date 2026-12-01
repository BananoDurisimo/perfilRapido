import { Encabezado } from "@/components/Encabezado";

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
      <main className="entrada mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>
    </>
  );
}
