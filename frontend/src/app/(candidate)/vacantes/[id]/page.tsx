import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { DetalleVacante } from "@/features/vacancies/components/DetalleVacante";

export const metadata = { title: "Vacante · PerfilRápido" };

export default function PaginaDetalleVacante() {
  return (
    <Suspense fallback={<Cargando />}>
      <DetalleVacante />
    </Suspense>
  );
}
