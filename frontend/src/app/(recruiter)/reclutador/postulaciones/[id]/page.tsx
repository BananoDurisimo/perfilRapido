import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { DetallePostulacionReclutador } from "@/features/job-applications/components/DetallePostulacionReclutador";

export const metadata = { title: "Revisar postulación · PerfilRápido" };

export default function PaginaRevisarPostulacion() {
  return (
    <Suspense fallback={<Cargando />}>
      <DetallePostulacionReclutador />
    </Suspense>
  );
}
