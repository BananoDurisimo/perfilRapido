import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { VerificacionCorreo } from "@/features/auth/components/VerificacionCorreo";

export const metadata = { title: "Verificar correo · PerfilRápido" };

export default function PaginaVerificacion() {
  return (
    <Suspense fallback={<Cargando />}>
      <VerificacionCorreo />
    </Suspense>
  );
}
