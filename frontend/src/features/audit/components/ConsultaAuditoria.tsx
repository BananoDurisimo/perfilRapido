"use client";

/** Consulta de la auditoría para el administrador (T25: RF-17). */

import { useEffect, useState, type FormEvent } from "react";

import { IconoBuscar, IconoEscudo } from "@/components/iconos";
import { Aviso, Boton, Esqueleto, EstadoVacio, Titulo } from "@/components/ui";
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
      <Titulo descripcion="Quién consultó, creó, modificó o eliminó datos de candidatos, y cuándo. Los registros no incluyen datos personales.">
        Auditoría
      </Titulo>
      <form
        onSubmit={filtrar}
        className="entrada mb-5 flex flex-wrap items-end gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs"
      >
        <div className="flex flex-col gap-1.5">
          <label htmlFor="operacion" className="text-sm font-medium text-slate-700">
            Operación
          </label>
          <select
            id="operacion"
            name="operacion"
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
          >
            <option value="">Todas</option>
            {Object.entries(ETIQUETAS_OPERACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {texto}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor="elemento" className="text-sm font-medium text-slate-700">
            Elemento
          </label>
          <input
            id="elemento"
            name="elemento"
            placeholder="candidato:12"
            maxLength={100}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor="desde" className="text-sm font-medium text-slate-700">
            Desde
          </label>
          <input
            id="desde"
            name="desde"
            type="date"
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor="hasta" className="text-sm font-medium text-slate-700">
            Hasta
          </label>
          <input
            id="hasta"
            name="hasta"
            type="date"
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
          />
        </div>
        <Boton type="submit">
          <IconoBuscar className="h-4 w-4" />
          Filtrar
        </Boton>
      </form>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resultado && <Esqueleto filas={3} />}
      {resultado?.registros.length === 0 && (
        <EstadoVacio icono={<IconoEscudo />}>No hay registros con estos filtros.</EstadoVacio>
      )}
      {resultado && resultado.registros.length > 0 && (
        <>
          <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-white shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
            <table className="w-full text-left text-sm">
              <caption className="sr-only">Registros de auditoría</caption>
              <thead className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase">
                <tr>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Fecha
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Usuario
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Operación
                  </th>
                  <th scope="col" className="px-4 py-3 font-medium">
                    Elemento
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {resultado.registros.map((r) => (
                  <tr key={r.id} className="transition-colors hover:bg-slate-50">
                    <td className="px-4 py-3 whitespace-nowrap text-slate-600">
                      {formatoFecha.format(new Date(r.fecha))}
                    </td>
                    <td className="px-4 py-3">{r.usuario_id ?? "Sistema o cuenta eliminada"}</td>
                    <td className="px-4 py-3">{ETIQUETAS_OPERACION[r.operacion] ?? r.operacion}</td>
                    <td className="px-4 py-3 font-mono text-xs">{r.elemento_afectado}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <nav
            aria-label="Paginación"
            className="mt-4 flex flex-wrap items-center justify-between gap-3 text-sm text-slate-600"
          >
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
