import { Titulo, Volver } from "@/components/ui";
import { FormularioCorreo } from "@/features/auth/components/FormularioCorreo";
import { T } from "@/components/T";

export const metadata = { title: "Recuperar contraseña · PerfilRápido" };

export default function PaginaRecuperar() {
  return (
    <>
      <Volver href="/login" className="mb-3">
        <T>Volver al inicio de sesión</T>
      </Volver>
      <Titulo>
        <T>Recuperar contraseña</T>
      </Titulo>
      <p className="mb-4 text-sm text-slate-700">
        <T>
          Escriba el correo de su cuenta. Si está registrado, le enviaremos un enlace para elegir
          una nueva contraseña. El enlace vence en 1 hora.
        </T>
      </p>
      <FormularioCorreo ruta="/auth/recuperar-contrasena" textoBoton="Enviar enlace" />
    </>
  );
}
