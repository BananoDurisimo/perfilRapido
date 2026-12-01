"use client";

/**
 * Gestión de usuarios y estado de las cuentas (T25: RF-05).
 *
 * El administrador crea y edita administradores y reclutadores (roles fijos) y
 * desactiva o reactiva cualquier cuenta, incluidas las de candidatos.
 */

import { useEffect, useState } from "react";

import { Aviso, Boton, Cargando, Titulo } from "@/components/ui";
import { FormularioUsuarioInterno } from "@/features/users/components/FormularioUsuarioInterno";
import { api, mensajeDeError } from "@/lib/api";
import type { UsuarioAdministrado } from "@/lib/esquemas";

const ETIQUETAS_ROL = {
  administrador: "Administrador",
  reclutador: "Reclutador",
  candidato: "Candidato",
} as const;
const ETIQUETAS_ESTADO = {
  pendiente_verificacion: "Pendiente de verificación",
  activo: "Activo",
  inactivo: "Inactivo",
} as const;

export function GestionUsuarios() {
  const [rol, setRol] = useState("");
  const [estado, setEstado] = useState("");
  const [usuarios, setUsuarios] = useState<UsuarioAdministrado[] | null>(null);
  const [editando, setEditando] = useState<number | null>(null);
  const [mensaje, setMensaje] = useState<{ tipo: "exito" | "error"; texto: string } | null>(null);

  useEffect(() => {
    const control = new AbortController();
    const parametros = new URLSearchParams();
    if (rol) parametros.set("rol", rol);
    if (estado) parametros.set("estado", estado);
    const consulta = parametros.size ? `?${parametros}` : "";
    api<UsuarioAdministrado[]>(`/admin/usuarios${consulta}`, { señal: control.signal })
      .then(setUsuarios)
      .catch((e) => {
        if (!control.signal.aborted) setMensaje({ tipo: "error", texto: mensajeDeError(e) });
      });
    return () => control.abort();
  }, [rol, estado]);

  function reemplazar(actualizado: UsuarioAdministrado) {
    setUsuarios((actuales) => {
      const lista = actuales ?? [];
      return lista.some((u) => u.id === actualizado.id)
        ? lista.map((u) => (u.id === actualizado.id ? actualizado : u))
        : [...lista, actualizado];
    });
  }

  async function cambiarEstado(usuario: UsuarioAdministrado, accion: "desactivar" | "reactivar") {
    setMensaje(null);
    try {
      reemplazar(
        await api<UsuarioAdministrado>(`/admin/usuarios/${usuario.id}/${accion}`, {
          metodo: "POST",
        }),
      );
      setMensaje({
        tipo: "exito",
        texto: `Cuenta de ${usuario.nombre} ${accion === "desactivar" ? "desactivada" : "reactivada"}.`,
      });
    } catch (e) {
      setMensaje({ tipo: "error", texto: mensajeDeError(e) });
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Titulo>Usuarios</Titulo>

      <section
        aria-labelledby="titulo-nuevo"
        className="rounded-lg border border-slate-200 bg-white p-5"
      >
        <h2 id="titulo-nuevo" className="mb-3 text-lg font-semibold">
          Nuevo usuario interno
        </h2>
        <FormularioUsuarioInterno
          onGuardado={(usuario) => {
            reemplazar(usuario);
            setMensaje({ tipo: "exito", texto: `Se creó la cuenta de ${usuario.nombre}.` });
          }}
        />
      </section>

      <section aria-labelledby="titulo-lista" className="flex flex-col gap-3">
        <h2 id="titulo-lista" className="text-lg font-semibold">
          Cuentas
        </h2>
        <div className="flex flex-wrap gap-4">
          <div className="flex items-center gap-2">
            <label htmlFor="filtro-rol" className="text-sm font-medium">
              Rol
            </label>
            <select
              id="filtro-rol"
              value={rol}
              onChange={(e) => setRol(e.target.value)}
              className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
            >
              <option value="">Todos</option>
              {Object.entries(ETIQUETAS_ROL).map(([valor, texto]) => (
                <option key={valor} value={valor}>
                  {texto}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-center gap-2">
            <label htmlFor="filtro-estado-cuenta" className="text-sm font-medium">
              Estado
            </label>
            <select
              id="filtro-estado-cuenta"
              value={estado}
              onChange={(e) => setEstado(e.target.value)}
              className="rounded-md border border-slate-300 px-2 py-1.5 text-sm"
            >
              <option value="">Todos</option>
              {Object.entries(ETIQUETAS_ESTADO).map(([valor, texto]) => (
                <option key={valor} value={valor}>
                  {texto}
                </option>
              ))}
            </select>
          </div>
        </div>

        {mensaje && <Aviso tipo={mensaje.tipo}>{mensaje.texto}</Aviso>}
        {!usuarios && !mensaje && <Cargando />}
        {usuarios?.length === 0 && (
          <p className="text-slate-600">No hay cuentas con estos filtros.</p>
        )}
        <ul className="flex flex-col gap-2">
          {usuarios?.map((usuario) => (
            <li key={usuario.id} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="font-medium">{usuario.nombre}</p>
                  <p className="text-sm text-slate-600">
                    {usuario.correo} · {ETIQUETAS_ROL[usuario.rol]} ·{" "}
                    {ETIQUETAS_ESTADO[usuario.estado]}
                  </p>
                </div>
                <div className="flex gap-2">
                  {usuario.rol !== "candidato" && (
                    <Boton
                      variante="secundario"
                      onClick={() => setEditando(editando === usuario.id ? null : usuario.id)}
                    >
                      Editar
                    </Boton>
                  )}
                  {usuario.estado === "inactivo" ? (
                    <Boton
                      variante="secundario"
                      onClick={() => cambiarEstado(usuario, "reactivar")}
                    >
                      Reactivar
                    </Boton>
                  ) : (
                    <Boton variante="peligro" onClick={() => cambiarEstado(usuario, "desactivar")}>
                      Desactivar
                    </Boton>
                  )}
                </div>
              </div>
              {editando === usuario.id && (
                <div className="mt-4 border-t border-slate-200 pt-4">
                  <FormularioUsuarioInterno
                    usuario={usuario}
                    onCancelar={() => setEditando(null)}
                    onGuardado={(actualizado) => {
                      reemplazar(actualizado);
                      setEditando(null);
                      setMensaje({ tipo: "exito", texto: "Guardamos los cambios." });
                    }}
                  />
                </div>
              )}
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
