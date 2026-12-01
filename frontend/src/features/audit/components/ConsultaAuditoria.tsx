"use client";

/** Consulta de la auditoría para el administrador (T25: RF-17). */

import { useEffect, useState, type FormEvent } from "react";

import { Aviso, Boton, Cargando, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { RegistroAuditoria } from "@/lib/esquemas";

export const TAMANO_PAGINA = 50;

const ETIQUETAS_OPERACION: Record<string, string> = {
  consulta: "Consulta",
  creacion: "Creación",
  modificacion: "Modificación",
  eliminacion: "Eliminación",
  eliminacion_por_inactividad: "Eliminación por inactividad",
};

const formatoFecha = new Intl.DateTimeFormat("es-CO", { dateStyle: "medium", timeStyle: "short" });

type Filtros = { operacion: string; elemento: string; desde: string; hasta: string };

export function ConsultaAuditoria() {
  const [filtros, setFiltros] = useState<Filtros>({
    operacion: "",
    elemento: "",
    desde: "",
    hasta: "",
  });
  const [pagina, setPagina] = useState(0);
  const [resultado, setResultado] = useState<{
    total: number;
    registros: RegistroAuditoria[];
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const control = new AbortController();
    const parametros = new URLSearchParams({
      limite: String(TAMANO_PAGINA),
      desplazamiento: String(pagina * TAMANO_PAGINA),
    });
    if (filtros.operacion) parametros.set("operacion", filtros.operacion);
    if (filtros.elemento) parametros.set("elemento", filtros.elemento);
    if (filtros.desde) parametros.set("desde", `${filtros.desde}T00:00:00`);
    if (filtros.hasta) parametros.set("hasta", `${filtros.hasta}T23:59:59`);
    api<{ total: number; registros: RegistroAuditoria[] }>(`/admin/auditoria?${parametros}`, {
      señal: control.signal,
    })
      .then((datos) => {
        setResultado(datos);
        setError(null);
      })
      .catch((e) => {
        if (!control.signal.aborted) setError(mensajeDeError(e));
      });
    return () => control.abort();
  }, [filtros, pagina]);

  function filtrar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = new FormData(evento.currentTarget);
    setResultado(null);
    setPagina(0);
    setFiltros({
      operacion: String(datos.get("operacion") ?? ""),
      elemento: String(datos.get("elemento") ?? "").trim(),
      desde: String(datos.get("desde") ?? ""),
      hasta: String(datos.get("hasta") ?? ""),
    });
  }

  const paginas = resultado ? Math.max(1, Math.ceil(resultado.total / TAMANO_PAGINA)) : 1;

  return (
    <>
      <Titulo>Auditoría</Titulo>
      <p className="mb-4 text-sm text-slate-600">
        Quién consultó, creó, modificó o eliminó datos de candidatos, y cuándo. Los registros no
        incluyen datos personales.
      </p>
      <form onSubmit={filtrar} className="mb-4 flex flex-wrap items-end gap-3">
        <div className="flex flex-col gap-1">
          <label htmlFor="operacion" className="text-sm font-medium">
            Operación
          </label>
          <select
            id="operacion"
            name="operacion"
            className="rounded-md border border-slate-300 px-2 py-1.5"
          >
            <option value="">Todas</option>
            {Object.entries(ETIQUETAS_OPERACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {texto}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="elemento" className="text-sm font-medium">
            Elemento
          </label>
          <input
            id="elemento"
            name="elemento"
            placeholder="candidato:12"
            maxLength={100}
            className="rounded-md border border-slate-300 px-2 py-1.5"
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="desde" className="text-sm font-medium">
            Desde
          </label>
          <input
            id="desde"
            name="desde"
            type="date"
            className="rounded-md border border-slate-300 px-2 py-1.5"
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor="hasta" className="text-sm font-medium">
            Hasta
          </label>
          <input
            id="hasta"
            name="hasta"
            type="date"
            className="rounded-md border border-slate-300 px-2 py-1.5"
          />
        </div>
        <Boton type="submit">Filtrar</Boton>
      </form>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resultado && <Cargando />}
      {resultado?.registros.length === 0 && (
        <p className="text-slate-600">No hay registros con estos filtros.</p>
      )}
      {resultado && resultado.registros.length > 0 && (
        <>
          <table className="w-full border-collapse overflow-hidden rounded-lg bg-white text-left text-sm">
            <caption className="sr-only">Registros de auditoría</caption>
            <thead className="bg-slate-100 text-slate-700">
              <tr>
                <th scope="col" className="px-4 py-2">
                  Fecha
                </th>
                <th scope="col" className="px-4 py-2">
                  Usuario
                </th>
                <th scope="col" className="px-4 py-2">
                  Operación
                </th>
                <th scope="col" className="px-4 py-2">
                  Elemento
                </th>
              </tr>
            </thead>
            <tbody>
              {resultado.registros.map((r) => (
                <tr key={r.id} className="border-t border-slate-200">
                  <td className="px-4 py-2">{formatoFecha.format(new Date(r.fecha))}</td>
                  <td className="px-4 py-2">{r.usuario_id ?? "Sistema o cuenta eliminada"}</td>
                  <td className="px-4 py-2">{ETIQUETAS_OPERACION[r.operacion] ?? r.operacion}</td>
                  <td className="px-4 py-2 font-mono">{r.elemento_afectado}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <nav aria-label="Paginación" className="mt-3 flex items-center gap-3 text-sm">
            <Boton
              variante="secundario"
              disabled={pagina === 0}
              onClick={() => setPagina((p) => p - 1)}
            >
              Anterior
            </Boton>
            <span>
              Página {pagina + 1} de {paginas} ({resultado.total} registros)
            </span>
            <Boton
              variante="secundario"
              disabled={pagina + 1 >= paginas}
              onClick={() => setPagina((p) => p + 1)}
            >
              Siguiente
            </Boton>
          </nav>
        </>
      )}
    </>
  );
}
