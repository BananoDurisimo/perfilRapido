"use client";

/**
 * Crear o editar un usuario interno (T25: RF-05). Solo roles fijos: administrador o
 * reclutador. Al editar, la contraseña es opcional.
 */

import { useState, type FormEvent } from "react";

import { Aviso, Boton, Campo, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaUsuarioInterno, type UsuarioAdministrado } from "@/lib/esquemas";

export function FormularioUsuarioInterno({
  usuario,
  onGuardado,
  onCancelar,
}: {
  usuario?: UsuarioAdministrado;
  onGuardado: (usuario: UsuarioAdministrado) => void;
  onCancelar?: () => void;
}) {
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const prefijo = usuario ? `usuario-${usuario.id}-` : "nuevo-";

  async function guardar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const datos = Object.fromEntries(new FormData(evento.currentTarget)) as Record<string, string>;
    const esquema = usuario
      ? esquemaUsuarioInterno.partial({ contrasena: true })
      : esquemaUsuarioInterno;
    const validacion = esquema.safeParse({
      ...datos,
      contrasena: datos.contrasena || undefined,
    });
    if (!validacion.success) {
      setErrores(erroresPorCampo(validacion.error));
      return;
    }
    setErrores({});
    setError(null);
    setEnviando(true);
    try {
      const guardado = await api<UsuarioAdministrado>(
        usuario ? `/admin/usuarios/${usuario.id}` : "/admin/usuarios",
        { metodo: usuario ? "PATCH" : "POST", cuerpo: validacion.data },
      );
      onGuardado(guardado);
      if (!usuario) evento.currentTarget?.reset();
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form onSubmit={guardar} noValidate className="flex flex-col gap-3">
      {error && <Aviso tipo="error">{error}</Aviso>}
      <div className="grid gap-3 sm:grid-cols-2">
        <Campo
          etiqueta="Nombre"
          nombre="nombre"
          id={`${prefijo}nombre`}
          defaultValue={usuario?.nombre}
          error={errores.nombre}
        />
        <Campo
          etiqueta="Correo"
          nombre="correo"
          id={`${prefijo}correo`}
          type="email"
          defaultValue={usuario?.correo}
          error={errores.correo}
        />
        <Campo
          etiqueta={usuario ? "Nueva contraseña (opcional)" : "Contraseña inicial"}
          nombre="contrasena"
          id={`${prefijo}contrasena`}
          type="password"
          autoComplete="new-password"
          error={errores.contrasena}
        />
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${prefijo}rol`} className="text-sm font-medium text-slate-700">
            Rol
          </label>
          <select
            id={`${prefijo}rol`}
            name="rol"
            defaultValue={usuario?.rol ?? "reclutador"}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100 focus:outline-none"
          >
            <option value="reclutador">Reclutador</option>
            <option value="administrador">Administrador</option>
          </select>
          {errores.rol && <p className="text-sm text-red-700">{errores.rol}</p>}
        </div>
      </div>
      <div className="flex gap-2">
        <Boton type="submit" disabled={enviando}>
          {enviando && <Spinner />}
          {enviando ? "Guardando…" : usuario ? "Guardar cambios" : "Crear usuario"}
        </Boton>
        {onCancelar && (
          <Boton type="button" variante="secundario" onClick={onCancelar}>
            Cancelar
          </Boton>
        )}
      </div>
    </form>
  );
}
