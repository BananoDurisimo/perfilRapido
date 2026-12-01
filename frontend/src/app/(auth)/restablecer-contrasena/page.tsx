import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { FormularioRestablecer } from "@/features/auth/components/FormularioRestablecer";

export const metadata = { title: "Nueva contraseña · PerfilRápido" };

export default function PaginaRestablecer() {
  return (
    <Suspense fallback={<Cargando />}>
      <FormularioRestablecer />
    </Suspense>
  );
}
