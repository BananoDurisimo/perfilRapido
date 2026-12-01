"use client";

/**
 * Revisión de una postulación por el reclutador (T24: RF-14, RF-15).
 *
 * Muestra el perfil, la marca de revisión y el análisis, y permite cambiar el estado de
 * forma manual. Ninguna acción es automática (Constitución 5.3). Mientras el análisis
 * está en proceso, la página lo consulta cada pocos segundos.
 */

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";

import { Aviso, Boton, Cargando, Titulo } from "@/components/ui";
import { PanelAnalisis } from "@/features/analysis/components/PanelAnalisis";
import { api, mensajeDeError } from "@/lib/api";
import {
  ETIQUETAS_ESTADO_POSTULACION,
  type DetallePostulacion,
  type EstadoPostulacion,
} from "@/lib/esquemas";

export const INTERVALO_CONSULTA_MS = 5000;
const MAXIMO_CONSULTAS = 24; // Dos minutos.

function Dato({ titulo, valor }: { titulo: string; valor: string | null }) {
  return (
    <div>
      <dt className="text-sm font-medium text-slate-500">{titulo}</dt>
      <dd className="whitespace-pre-line">{valor || "No registrado"}</dd>
    </div>
  );
}

export function DetallePostulacionReclutador() {
  const id = Number(useParams<{ id: string }>().id);
  const [detalle, setDetalle] = useState<DetallePostulacion | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [mensajeEstado, setMensajeEstado] = useState<{
    tipo: "exito" | "error";
    texto: string;
  } | null>(null);
  const [guardando, setGuardando] = useState(false);
  const [consultas, setConsultas] = useState(0);

  const cargar = useCallback(
    () =>
      api<DetallePostulacion>(`/reclutador/postulaciones/${id}`)
        .then(setDetalle)
        .catch((e) => setError(mensajeDeError(e))),
    [id],
  );

  useEffect(() => {
    cargar();
  }, [cargar]);

  const enProceso =
    !detalle?.analisis ||
    detalle.analisis.estado === "pendiente" ||
    detalle.analisis.estado === "en_procesamiento";

  useEffect(() => {
    if (!detalle || !enProceso || consultas >= MAXIMO_CONSULTAS) return;
    const temporizador = setTimeout(() => {
      setConsultas((n) => n + 1);
      cargar();
    }, INTERVALO_CONSULTA_MS);
    return () => clearTimeout(temporizador);
  }, [detalle, enProceso, consultas, cargar]);

  async function cambiarEstado(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const estado = new FormData(evento.currentTarget).get("estado") as EstadoPostulacion;
    setGuardando(true);
    setMensajeEstado(null);
    try {
      await api(`/reclutador/postulaciones/${id}/estado`, { metodo: "PUT", cuerpo: { estado } });
      setDetalle((actual) => (actual ? { ...actual, estado } : actual));
      setMensajeEstado({ tipo: "exito", texto: "Estado actualizado." });
    } catch (e) {
      setMensajeEstado({ tipo: "error", texto: mensajeDeError(e) });
    } finally {
      setGuardando(false);
    }
  }

  if (error) return <Aviso tipo="error">{error}</Aviso>;
  if (!detalle) return <Cargando />;

  return (
    <div className="flex flex-col gap-5">
      <Link
        href={`/reclutador/vacantes/${detalle.vacante_id}/postulaciones`}
        className="text-sm text-indigo-700 underline"
      >
        ← Volver a las postulaciones
      </Link>
      <div>
        <Titulo>{detalle.nombre_candidato}</Titulo>
        <p className="-mt-3 text-slate-600">Postulación a {detalle.cargo}</p>
      </div>

      {detalle.requiere_revision && (
        <Aviso tipo="info">
          La hoja de vida tenía texto oculto o instrucciones para la IA. Se excluyeron del análisis;
          revise el perfil con atención.
        </Aviso>
      )}

      <form
        onSubmit={cambiarEstado}
        className="flex flex-wrap items-end gap-3 rounded-lg border border-slate-200 bg-white p-5"
      >
        <div className="flex flex-col gap-1">
          <label htmlFor="estado" className="text-sm font-medium">
            Estado de la postulación
          </label>
          <select
            id="estado"
            name="estado"
            defaultValue={detalle.estado}
            key={detalle.estado}
            className="rounded-md border border-slate-300 px-2 py-1.5"
          >
            {Object.entries(ETIQUETAS_ESTADO_POSTULACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {texto}
              </option>
            ))}
          </select>
        </div>
        <Boton type="submit" disabled={guardando}>
          {guardando ? "Guardando…" : "Guardar estado"}
        </Boton>
        {mensajeEstado && (
          <div className="w-full">
            <Aviso tipo={mensajeEstado.tipo}>{mensajeEstado.texto}</Aviso>
          </div>
        )}
      </form>

      <div className="grid gap-5 lg:grid-cols-2">
        <PanelAnalisis
          postulacionId={detalle.id}
          analisis={detalle.analisis}
          onCambio={(analisis) => {
            setConsultas(0);
            setDetalle((actual) => (actual ? { ...actual, analisis } : actual));
          }}
        />
        <section
          aria-labelledby="titulo-perfil"
          className="rounded-lg border border-slate-200 bg-white p-5"
        >
          <h2 id="titulo-perfil" className="text-lg font-semibold">
            Perfil del candidato
          </h2>
          <dl className="mt-4 flex flex-col gap-3">
            <Dato titulo="Correo" valor={detalle.correo_candidato} />
            <Dato titulo="Teléfono" valor={detalle.telefono} />
            <Dato titulo="Formación" valor={detalle.formacion} />
            <Dato titulo="Experiencia" valor={detalle.experiencia} />
            <Dato titulo="Certificaciones" valor={detalle.certificaciones} />
            <Dato titulo="Habilidades" valor={detalle.habilidades.join(", ")} />
          </dl>
        </section>
      </div>
    </div>
  );
}
