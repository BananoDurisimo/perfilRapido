"use client";

/** Acciones de estado de una vacante: publicar, cerrar y eliminar borradores (T23). */

import { useState } from "react";

import { Aviso, Boton, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { Vacante } from "@/lib/esquemas";

export function AccionesVacante({
  vacante,
  onCambio,
  onEliminada,
}: {
  vacante: Vacante;
  onCambio: (vacante: Vacante) => void;
  onEliminada: () => void;
}) {
  const [error, setError] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);

  async function ejecutar(accion: () => Promise<void>) {
    setOcupado(true);
    setError(null);
    try {
      await accion();
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setOcupado(false);
    }
  }

  const cambiarEstado = (accion: "publicar" | "cerrar") =>
    ejecutar(async () =>
      onCambio(
        await api<Vacante>(`/reclutador/vacantes/${vacante.id}/${accion}`, { metodo: "POST" }),
      ),
    );

  const eliminar = () =>
    ejecutar(async () => {
      if (!window.confirm(`¿Eliminar el borrador "${vacante.cargo}"?`)) return;
      await api(`/reclutador/vacantes/${vacante.id}`, { metodo: "DELETE" });
      onEliminada();
    });

  return (
    <div className="flex flex-col gap-2">
      {error && <Aviso tipo="error">{error}</Aviso>}
      <div className="flex flex-wrap gap-2">
        {vacante.estado !== "publicada" && (
          <Boton onClick={() => cambiarEstado("publicar")} disabled={ocupado}>
            {ocupado && <Spinner />}
            {vacante.estado === "cerrada" ? "Volver a publicar" : "Publicar"}
          </Boton>
        )}
        {vacante.estado === "publicada" && (
          <Boton variante="secundario" onClick={() => cambiarEstado("cerrar")} disabled={ocupado}>
            Cerrar vacante
          </Boton>
        )}
        {vacante.estado === "borrador" && (
          <Boton variante="peligro" onClick={eliminar} disabled={ocupado}>
            Eliminar borrador
          </Boton>
        )}
      </div>
    </div>
  );
}
