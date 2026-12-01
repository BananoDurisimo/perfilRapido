"use client";

/**
 * Formulario de vacante con requisitos (T23: RF-06). Sirve para crear y para modificar.
 *
 * Los campos de habilidad no son controlados y se leen con FormData al guardar.
 */

import { useRef, useState, type FormEvent } from "react";

import { AreaTexto, Aviso, Boton, Campo } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaVacante, type Vacante } from "@/lib/esquemas";

type Requisito = { clave: number; habilidad: string; nivel: string };

export function FormularioVacante({
  vacante,
  onGuardada,
}: {
  vacante?: Vacante;
  onGuardada: (vacante: Vacante) => void;
}) {
  // Claves deterministas (0, 1, 2…): el servidor y el navegador generan los mismos
  // nombres de campo al hidratar la página prerenderizada (defecto E-06).
  const [requisitos, setRequisitos] = useState<Requisito[]>(() =>
    vacante?.requisitos.length
      ? vacante.requisitos.map((r, i) => ({
          clave: i,
          habilidad: r.habilidad,
          nivel: r.nivel ?? "",
        }))
      : [{ clave: 0, habilidad: "", nivel: "" }],
  );
  const siguienteClave = useRef(Math.max(vacante?.requisitos.length ?? 0, 1));
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = new FormData(evento.currentTarget);
    const texto = (campo: string) => String(datos.get(campo) ?? "").trim() || undefined;
    const validacion = esquemaVacante.safeParse({
      cargo: String(datos.get("cargo") ?? ""),
      descripcion: String(datos.get("descripcion") ?? ""),
      formacion_requerida: texto("formacion_requerida"),
      experiencia_requerida: texto("experiencia_requerida"),
      requisitos: requisitos
        .map((r) => ({
          habilidad: String(datos.get(`habilidad-${r.clave}`) ?? "").trim(),
          nivel: String(datos.get(`nivel-${r.clave}`) ?? "").trim() || undefined,
        }))
        .filter((r) => r.habilidad),
    });
    if (!validacion.success) {
      setErrores(erroresPorCampo(validacion.error));
      return;
    }
    setErrores({});
    setError(null);
    setEnviando(true);
    try {
      const guardada = await api<Vacante>(
        vacante ? `/reclutador/vacantes/${vacante.id}` : "/reclutador/vacantes",
        { metodo: vacante ? "PUT" : "POST", cuerpo: validacion.data },
      );
      onGuardada(guardada);
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={guardar} noValidate className="flex flex-col gap-4">
      {error && <Aviso tipo="error">{error}</Aviso>}
      <Campo etiqueta="Cargo" nombre="cargo" defaultValue={vacante?.cargo} error={errores.cargo} />
      <AreaTexto
        etiqueta="Descripción"
        nombre="descripcion"
        rows={5}
        defaultValue={vacante?.descripcion}
        error={errores.descripcion}
      />
      <AreaTexto
        etiqueta="Formación requerida"
        nombre="formacion_requerida"
        defaultValue={vacante?.formacion_requerida ?? ""}
      />
      <AreaTexto
        etiqueta="Experiencia requerida"
        nombre="experiencia_requerida"
        defaultValue={vacante?.experiencia_requerida ?? ""}
      />

      <fieldset className="flex flex-col gap-2 rounded-md border border-slate-200 p-3">
        <legend className="px-1 text-sm font-medium">Habilidades requeridas</legend>
        {errores.requisitos && <p className="text-sm text-red-700">{errores.requisitos}</p>}
        {requisitos.map((requisito, indice) => (
          <div key={requisito.clave} className="flex flex-wrap items-end gap-2">
            <div className="flex flex-1 flex-col gap-1">
              <label htmlFor={`habilidad-${requisito.clave}`} className="text-xs text-slate-600">
                Habilidad {indice + 1}
              </label>
              <input
                id={`habilidad-${requisito.clave}`}
                name={`habilidad-${requisito.clave}`}
                defaultValue={requisito.habilidad}
                maxLength={100}
                className="rounded-md border border-slate-300 px-3 py-1.5"
              />
            </div>
            <div className="flex w-36 flex-col gap-1">
              <label htmlFor={`nivel-${requisito.clave}`} className="text-xs text-slate-600">
                Nivel (opcional)
              </label>
              <input
                id={`nivel-${requisito.clave}`}
                name={`nivel-${requisito.clave}`}
                defaultValue={requisito.nivel}
                maxLength={30}
                className="rounded-md border border-slate-300 px-3 py-1.5"
              />
            </div>
            <Boton
              type="button"
              variante="secundario"
              aria-label={`Quitar habilidad ${indice + 1}`}
              onClick={() => setRequisitos((r) => r.filter((x) => x.clave !== requisito.clave))}
            >
              Quitar
            </Boton>
          </div>
        ))}
        <Boton
          type="button"
          variante="secundario"
          className="self-start"
          onClick={() =>
            setRequisitos((r) => [
              ...r,
              { clave: siguienteClave.current++, habilidad: "", nivel: "" },
            ])
          }
        >
          Agregar habilidad
        </Boton>
      </fieldset>

      <Boton type="submit" disabled={enviando} className="self-start">
        {enviando ? "Guardando…" : vacante ? "Guardar cambios" : "Crear vacante (borrador)"}
      </Boton>
    </form>
  );
}
