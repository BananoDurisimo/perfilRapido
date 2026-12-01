import { Encabezado } from "@/components/Encabezado";

/** Panel del administrador (T19). El proxy solo deja entrar al rol administrador. */
export default function LayoutAdministrador({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Encabezado
        titulo="Panel del administrador"
        enlaces={[
          { href: "/admin/usuarios", texto: "Usuarios" },
          { href: "/admin/auditoria", texto: "Auditoría" },
        ]}
      />
      <main className="entrada mx-auto w-full max-w-6xl flex-1 px-4 py-8">{children}</main>
    </>
  );
}
