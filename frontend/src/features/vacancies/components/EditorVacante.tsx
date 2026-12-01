"use client";

/** Crear o editar una vacante y cambiar su estado (T23: RF-06). */

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Aviso, Cargando, Titulo } from "@/components/ui";
import { AccionesVacante } from "@/features/vacancies/components/AccionesVacante";
import { FormularioVacante } from "@/features/vacancies/components/FormularioVacante";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_VACANTE, type Vacante } from "@/lib/esquemas";

export function NuevaVacante() {
  const router = useRouter();
  return (
    <>
      <Titulo>Nueva vacante</Titulo>
      <p className="mb-4 text-sm text-slate-600">
        La vacante se crea como borrador; los candidatos la ven cuando la publique.
      </p>
      <FormularioVacante
        onGuardada={(vacante) => router.replace(`/reclutador/vacantes/${vacante.id}`)}
      />
    </>
  );
}

export function EditorVacante() {
  const router = useRouter();
  const id = Number(useParams<{ id: string }>().id);
  const [vacante, setVacante] = useState<Vacante | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [guardada, setGuardada] = useState(false);

  useEffect(() => {
    api<Vacante>(`/reclutador/vacantes/${id}`)
      .then(setVacante)
      .catch((e) => setError(mensajeDeError(e)));
  }, [id]);

  return (
    <div className="flex flex-col gap-4">
      <Link href="/reclutador/vacantes" className="text-sm text-indigo-700 underline">
        ← Volver a mis vacantes
      </Link>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !vacante && <Cargando />}
      {vacante && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <Titulo>{vacante.cargo}</Titulo>
            <span className="rounded bg-slate-100 px-2 py-1 text-sm">
              Estado: {ETIQUETAS_ESTADO_VACANTE[vacante.estado]}
            </span>
          </div>
          <AccionesVacante
            vacante={vacante}
            onCambio={setVacante}
            onEliminada={() => router.replace("/reclutador/vacantes")}
          />
          <Link
            href={`/reclutador/vacantes/${vacante.id}/postulaciones`}
            className="self-start text-sm font-medium text-indigo-700 underline"
          >
            Ver postulaciones de esta vacante
          </Link>
          {guardada && <Aviso tipo="exito">Guardamos los cambios.</Aviso>}
          {vacante.estado === "cerrada" ? (
            <Aviso tipo="info">Una vacante cerrada no se modifica; vuelva a publicarla.</Aviso>
          ) : (
            <FormularioVacante
              key={vacante.fecha_creacion + vacante.estado}
              vacante={vacante}
              onGuardada={(actualizada) => {
                setVacante(actualizada);
                setGuardada(true);
              }}
            />
          )}
        </>
      )}
    </div>
  );
}
