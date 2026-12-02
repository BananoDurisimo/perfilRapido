import { Suspense } from "react";

import { Cargando } from "@/components/ui";
import { BuscadorVacantes } from "@/features/vacancies/components/BuscadorVacantes";

/** La lista vive en el layout: no se recarga al pasar de una vacante a otra. */
export default function LayoutVacantes({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<Cargando />}>
      <BuscadorVacantes>{children}</BuscadorVacantes>
    </Suspense>
  );
}
