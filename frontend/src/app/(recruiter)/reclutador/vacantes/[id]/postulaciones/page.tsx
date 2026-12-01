import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { PostulacionesVacante } from "@/features/job-applications/components/PostulacionesVacante";

export const metadata = { title: "Postulaciones · PerfilRápido" };

export default function PaginaPostulacionesVacante() {
  return (
    <Suspense fallback={<Cargando />}>
      <PostulacionesVacante />
    </Suspense>
  );
}
