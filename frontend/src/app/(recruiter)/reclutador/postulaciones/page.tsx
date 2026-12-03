import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { PostulacionesReclutador } from "@/features/job-applications/components/PostulacionesReclutador";

export const metadata = { title: "Postulaciones · PerfilRápido" };

export default function PaginaPostulaciones() {
  return (
    <Suspense fallback={<Cargando />}>
      <PostulacionesReclutador />
    </Suspense>
  );
}
