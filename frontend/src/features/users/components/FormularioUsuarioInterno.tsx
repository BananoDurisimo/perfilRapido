"use client";

/**
 * Crear o editar un usuario interno (T25: RF-05). Solo roles fijos: administrador o
 * reclutador. Al editar, la contraseña es opcional.
 */

import { useState, type FormEvent } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Campo, ESTILO_FILTRO, Spinner } from "@/components/ui";
import { api, mensajeDeError } from "@/lib/api";
import { erroresPorCampo, esquemaUsuarioInterno, type UsuarioAdministrado } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export function FormularioUsuarioInterno({
  usuario,
  onGuardado,
  onCancelar,
}: {
  usuario?: UsuarioAdministrado;
  onGuardado: (usuario: UsuarioAdministrado) => void;
  onCancelar?: () => void;
}) {
  const t = useTexto();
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
          etiqueta={t("Nombre")}
          nombre="nombre"
          id={`${prefijo}nombre`}
          defaultValue={usuario?.nombre}
          error={errores.nombre}
        />
        <Campo
          etiqueta={t("Correo")}
          nombre="correo"
          id={`${prefijo}correo`}
          type="email"
          defaultValue={usuario?.correo}
          error={errores.correo}
        />
        <Campo
          etiqueta={usuario ? t("Nueva contraseña (opcional)") : t("Contraseña inicial")}
          nombre="contrasena"
          id={`${prefijo}contrasena`}
          type="password"
          autoComplete="new-password"
          error={errores.contrasena}
        />
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${prefijo}rol`} className="text-sm font-medium text-slate-700">
            {t("Rol")}
          </label>
          <select
            id={`${prefijo}rol`}
            name="rol"
            defaultValue={usuario?.rol ?? "reclutador"}
            className={`${ESTILO_FILTRO} sm:min-h-11 sm:w-full`}
          >
            <option value="reclutador">{t("Reclutador")}</option>
            <option value="administrador">{t("Administrador")}</option>
          </select>
          {errores.rol && <p className="text-sm text-red-700">{t(errores.rol)}</p>}
        </div>
      </div>
      <div className="flex gap-2">
        <Boton type="submit" disabled={enviando}>
          {enviando && <Spinner />}
          <TextoFijo>
            {enviando ? "Guardando…" : usuario ? "Guardar cambios" : "Crear usuario"}
          </TextoFijo>
        </Boton>
        {onCancelar && (
          <Boton type="button" variante="secundario" onClick={onCancelar}>
            <TextoFijo>Cancelar</TextoFijo>
          </Boton>
        )}
      </div>
    </form>
  );
}
