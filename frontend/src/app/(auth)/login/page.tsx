import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { FormularioLogin } from "@/features/auth/components/FormularioLogin";

export const metadata = { title: "Iniciar sesión · PerfilRápido" };

export default function PaginaLogin() {
  return (
    <Suspense fallback={<Cargando />}>
      <FormularioLogin />
    </Suspense>
  );
}
