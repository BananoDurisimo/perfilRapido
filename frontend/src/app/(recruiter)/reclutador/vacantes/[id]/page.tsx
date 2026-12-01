import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { EditorVacante } from "@/features/vacancies/components/EditorVacante";

export const metadata = { title: "Vacante · PerfilRápido" };

export default function PaginaEditarVacante() {
  return (
    <Suspense fallback={<Cargando />}>
      <EditorVacante />
    </Suspense>
  );
}
