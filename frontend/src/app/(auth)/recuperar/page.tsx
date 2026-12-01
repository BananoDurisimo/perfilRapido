import Link from "next/link";

import { Titulo } from "@/components/ui";
import { FormularioCorreo } from "@/features/auth/components/FormularioCorreo";

export const metadata = { title: "Recuperar contraseña · PerfilRápido" };

export default function PaginaRecuperar() {
  return (
    <>
      <Titulo>Recuperar contraseña</Titulo>
      <p className="mb-4 text-sm text-slate-700">
        Escriba el correo de su cuenta. Si está registrado, le enviaremos un enlace para elegir una
        nueva contraseña. El enlace vence en 1 hora.
      </p>
      <FormularioCorreo ruta="/auth/recuperar-contrasena" textoBoton="Enviar enlace" />
      <Link href="/login" className="mt-4 inline-block text-sm text-indigo-700 underline">
        Volver al inicio de sesión
      </Link>
    </>
  );
}
