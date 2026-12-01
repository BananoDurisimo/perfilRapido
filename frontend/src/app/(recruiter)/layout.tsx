import { Encabezado } from "@/components/Encabezado";

/** Panel del reclutador (T19). El proxy solo deja entrar al rol reclutador. */
export default function LayoutReclutador({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Encabezado
        titulo="Panel del reclutador"
        enlaces={[
          { href: "/reclutador", texto: "Resumen" },
          { href: "/reclutador/vacantes", texto: "Vacantes" },
        ]}
      />
      <main className="entrada mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>
    </>
  );
}
