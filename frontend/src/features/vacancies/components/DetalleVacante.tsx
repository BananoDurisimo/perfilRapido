"use client";

/** Vacante elegida en /vacantes/<id> (T21: RF-07 y RF-11). */

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Aviso, Esqueleto, Volver } from "@/components/ui";
import { useVacantesListadas } from "@/features/vacancies/components/BuscadorVacantes";
import { FichaVacante } from "@/features/vacancies/components/FichaVacante";
import { api, mensajeDeError } from "@/lib/api";
import type { Vacante } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export function DetalleVacante() {
  const t = useTexto();
  const id = Number(useParams<{ id: string }>().id);
  const idValido = Number.isInteger(id) && id > 0;
  // Si ya está en la lista se muestra de inmediato mientras llega la versión actual.
  const listada = useVacantesListadas()?.todas.find((v) => v.id === id) ?? null;
  const [resultado, setResultado] = useState<{
    id: number;
    vacante?: Vacante;
    error?: string;
  } | null>(null);

  useEffect(() => {
    if (!idValido) return;
    const control = new AbortController();
    api<Vacante>(`/vacantes/${id}`, { señal: control.signal })
      .then((vacante) => setResultado({ id, vacante }))
      .catch((e) => {
        if (!control.signal.aborted) setResultado({ id, error: mensajeDeError(e) });
      });
    return () => control.abort();
  }, [id, idValido]);

  // Una respuesta anterior puede ser de otra vacante: solo vale si es de esta.
  const propio = resultado?.id === id ? resultado : null;
  const actual = propio?.error ? null : (propio?.vacante ?? listada);
  // La recomendación solo viene en el listado.
  const vacante = actual && { ...actual, recomendada: listada?.recomendada };

  return (
    <div className="flex flex-col gap-3">
      <Volver href="/vacantes" className="lg:hidden">
        {t("Volver a las vacantes")}
      </Volver>
      {!idValido && <Aviso tipo="error">{t("La vacante no existe.")}</Aviso>}
      {propio?.error && <Aviso tipo="error">{propio.error}</Aviso>}
      {idValido && !propio?.error && !vacante && <Esqueleto filas={2} />}
      {vacante && <FichaVacante key={vacante.id} vacante={vacante} />}
    </div>
  );
}
