"use client";

/** Crear o editar una vacante y cambiar su estado (T23: RF-06). */

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { IconoFlecha } from "@/components/iconos";
import { Aviso, Esqueleto, Insignia, Titulo, Volver } from "@/components/ui";
import { AccionesVacante } from "@/features/vacancies/components/AccionesVacante";
import { FormularioVacante } from "@/features/vacancies/components/FormularioVacante";
import { TONO_ESTADO } from "@/features/vacancies/components/VacantesReclutador";
import { api, mensajeDeError } from "@/lib/api";
import { ETIQUETAS_ESTADO_VACANTE, type Vacante } from "@/lib/esquemas";
import { enIdioma } from "@/lib/ofertas";
import { useIdioma, useTexto } from "@/lib/useTexto";

export function NuevaVacante() {
  const t = useTexto();
  const router = useRouter();
  return (
    <>
      <Titulo
        descripcion={t(
          "La vacante se crea como borrador; los candidatos la ven cuando la publique.",
        )}
      >
        {t("Nueva vacante")}
      </Titulo>
      <FormularioVacante
        onGuardada={(vacante) => router.replace(`/reclutador/vacantes/${vacante.id}`)}
      />
    </>
  );
}

export function EditorVacante() {
  const t = useTexto();
  const idioma = useIdioma();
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
      <Volver href="/reclutador/vacantes">{t("Volver a mis vacantes")}</Volver>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !vacante && <Esqueleto filas={2} />}
      {vacante && (
        <>
          <div className="flex flex-wrap items-start justify-between gap-3">
            <Titulo>{enIdioma(vacante, idioma).cargo}</Titulo>
            <Insignia tono={TONO_ESTADO[vacante.estado]}>
              {t("Estado")}: {t(ETIQUETAS_ESTADO_VACANTE[vacante.estado])}
            </Insignia>
          </div>
          <AccionesVacante
            vacante={vacante}
            onCambio={setVacante}
            onEliminada={() => router.replace("/reclutador/vacantes")}
          />
          <Link
            href={`/reclutador/vacantes/${vacante.id}/postulaciones`}
            className="group inline-flex items-center gap-1 self-start text-sm font-medium text-enlace"
          >
            {t("Ver postulaciones de esta vacante")}
            <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
          </Link>
          {guardada && <Aviso tipo="exito">{t("Guardamos los cambios.")}</Aviso>}
          {vacante.estado === "cerrada" ? (
            <Aviso tipo="info">
              {t("Una vacante cerrada no se modifica; vuelva a publicarla.")}
            </Aviso>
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
