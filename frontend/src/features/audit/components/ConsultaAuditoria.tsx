"use client";

/** Consulta de la auditoría para el administrador (T25: RF-17). */

import { useEffect, useState, type FormEvent } from "react";

import { IconoBuscar, IconoEscudo } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, ESTILO_FILTRO, Esqueleto, EstadoVacio, Titulo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import type { RegistroAuditoria } from "@/lib/esquemas";
import { formatearFecha } from "@/lib/idioma";
import { useIdioma, useTexto } from "@/lib/useTexto";

export const TAMANO_PAGINA = 50;

const ETIQUETAS_OPERACION: Record<string, string> = {
  consulta: "Consulta",
  creacion: "Creación",
  modificacion: "Modificación",
  eliminacion: "Eliminación",
  eliminacion_por_inactividad: "Eliminación por inactividad",
};

const FORMATO_FECHA = { dateStyle: "medium", timeStyle: "short" } as const;

type Filtros = { operacion: string; elemento: string; desde: string; hasta: string };

export function ConsultaAuditoria() {
  const t = useTexto();
  const idioma = useIdioma();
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
      <Titulo
        descripcion={t(
          "Quién consultó, creó, modificó o eliminó datos de candidatos, y cuándo. Los registros no incluyen datos personales.",
        )}
      >
        {t("Auditoría")}
      </Titulo>
      <form
        onSubmit={filtrar}
        className="entrada mb-5 grid grid-cols-1 items-end gap-3 min-[420px]:grid-cols-2 sm:flex sm:flex-wrap rounded-2xl border border-slate-200 bg-superficie p-4 shadow-xs"
      >
        <div className="flex min-w-0 flex-col gap-1.5">
          <label htmlFor="operacion" className="text-sm font-medium text-slate-700">
            {t("Operación")}
          </label>
          <select id="operacion" name="operacion" className={ESTILO_FILTRO}>
            <option value="">{t("Todas")}</option>
            {Object.entries(ETIQUETAS_OPERACION).map(([valor, texto]) => (
              <option key={valor} value={valor}>
                {t(texto)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex min-w-0 flex-col gap-1.5">
          <label htmlFor="elemento" className="text-sm font-medium text-slate-700">
            {t("Elemento")}
          </label>
          <input
            id="elemento"
            name="elemento"
            placeholder={t("candidato:12")}
            maxLength={100}
            className={ESTILO_FILTRO}
          />
        </div>
        <div className="flex min-w-0 flex-col gap-1.5">
          <label htmlFor="desde" className="text-sm font-medium text-slate-700">
            {t("Desde")}
          </label>
          <input id="desde" name="desde" type="date" className={ESTILO_FILTRO} />
        </div>
        <div className="flex min-w-0 flex-col gap-1.5">
          <label htmlFor="hasta" className="text-sm font-medium text-slate-700">
            {t("Hasta")}
          </label>
          <input id="hasta" name="hasta" type="date" className={ESTILO_FILTRO} />
        </div>
        <Boton type="submit" className="col-span-full">
          <IconoBuscar className="h-4 w-4" />
          <TextoFijo>Filtrar</TextoFijo>
        </Boton>
      </form>

      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !resultado && <Esqueleto filas={3} />}
      {resultado?.registros.length === 0 && (
        <EstadoVacio icono={<IconoEscudo />}>
          {t("No hay registros con estos filtros.")}
        </EstadoVacio>
      )}
      {resultado && resultado.registros.length > 0 && (
        <>
          <div className="entrada overflow-x-auto rounded-2xl border border-slate-200/80 bg-superficie shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
            <table role="table" className="tabla-tarjetas w-full text-left text-sm">
              <caption className="sr-only">{t("Registros de auditoría")}</caption>
              <thead
                role="rowgroup"
                className="border-b border-slate-200 bg-slate-50 text-xs tracking-wide text-slate-500 uppercase"
              >
                <tr role="row">
                  <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                    {t("Fecha")}
                  </th>
                  <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                    {t("Usuario")}
                  </th>
                  <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                    {t("Operación")}
                  </th>
                  <th role="columnheader" scope="col" className="px-4 py-3 font-medium">
                    {t("Elemento")}
                  </th>
                </tr>
              </thead>
              <tbody role="rowgroup" className="divide-y divide-slate-100">
                {resultado.registros.map((r) => (
                  <tr role="row" key={r.id} className="transition-colors hover:bg-slate-50">
                    <td
                      role="cell"
                      data-titulo={t("Fecha")}
                      className="md:px-4 md:py-3 whitespace-nowrap text-slate-600"
                    >
                      {formatearFecha(r.fecha, idioma, FORMATO_FECHA)}
                    </td>
                    <td role="cell" data-titulo={t("Usuario")} className="md:px-4 md:py-3">
                      {r.usuario_id ?? t("Sistema o cuenta eliminada")}
                    </td>
                    <td role="cell" data-titulo={t("Operación")} className="md:px-4 md:py-3">
                      {t(ETIQUETAS_OPERACION[r.operacion] ?? r.operacion)}
                    </td>
                    <td
                      role="cell"
                      data-titulo={t("Elemento")}
                      className="md:px-4 md:py-3 font-mono text-xs"
                    >
                      {r.elemento_afectado}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <nav
            aria-label={t("Paginación")}
            className="mt-4 flex flex-wrap items-center justify-between gap-3 text-sm text-slate-600"
          >
            <Boton
              variante="secundario"
              disabled={pagina === 0}
              onClick={() => setPagina((p) => p - 1)}
            >
              <TextoFijo>Anterior</TextoFijo>
            </Boton>
            <span>
              {t("Página {pagina} de {paginas} ({total} registros)", {
                pagina: pagina + 1,
                paginas,
                total: resultado.total,
              })}
            </span>
            <Boton
              variante="secundario"
              disabled={pagina + 1 >= paginas}
              onClick={() => setPagina((p) => p + 1)}
            >
              <TextoFijo>Siguiente</TextoFijo>
            </Boton>
          </nav>
        </>
      )}
    </>
  );
}
