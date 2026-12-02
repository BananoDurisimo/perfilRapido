"use client";

/**
 * Gestión de usuarios y estado de las cuentas (T25: RF-05).
 *
 * El administrador crea y edita administradores y reclutadores (roles fijos) y
 * desactiva o reactiva cualquier cuenta, incluidas las de candidatos. También puede
 * eliminar cuentas (por ejemplo, registros que nunca verificaron el correo); el backend
 * impide eliminar la propia cuenta o la de un reclutador con vacantes.
 */

import { useEffect, useState } from "react";

import { IconoUsuarios } from "@/components/iconos";
import { Aviso, Boton, Esqueleto, EstadoVacio, Insignia, Titulo } from "@/components/ui";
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

  async function eliminar(usuario: UsuarioAdministrado) {
    if (
      !window.confirm(
        `¿Eliminar la cuenta de ${usuario.nombre}? Se borrarán sus datos y no se puede deshacer.`,
      )
    ) {
      return;
    }
    setMensaje(null);
    try {
      await api(`/admin/usuarios/${usuario.id}`, { metodo: "DELETE" });
      setUsuarios((actuales) => (actuales ?? []).filter((u) => u.id !== usuario.id));
      setEditando((actual) => (actual === usuario.id ? null : actual));
      setMensaje({ tipo: "exito", texto: `Se eliminó la cuenta de ${usuario.nombre}.` });
    } catch (e) {
      setMensaje({ tipo: "error", texto: mensajeDeError(e) });
    }
  }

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
      <Titulo descripcion="Cree cuentas para el equipo de selección y administre el acceso.">
        Usuarios
      </Titulo>

      <section
        aria-labelledby="titulo-nuevo"
        className="entrada rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]"
      >
        <h2 id="titulo-nuevo" className="mb-4 text-lg font-semibold text-tinta">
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
        <h2 id="titulo-lista" className="text-lg font-semibold text-tinta">
          Cuentas
        </h2>
        <div className="flex flex-wrap gap-4">
          <div className="flex items-center gap-2">
            <label htmlFor="filtro-rol" className="text-sm font-medium text-slate-700">
              Rol
            </label>
            <select
              id="filtro-rol"
              value={rol}
              onChange={(e) => setRol(e.target.value)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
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
            <label htmlFor="filtro-estado-cuenta" className="text-sm font-medium text-slate-700">
              Estado
            </label>
            <select
              id="filtro-estado-cuenta"
              value={estado}
              onChange={(e) => setEstado(e.target.value)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm shadow-xs transition-colors hover:border-slate-400 focus:border-marca-500 focus:ring-4 focus:ring-marca-100 focus:outline-none"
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
        {!usuarios && !mensaje && <Esqueleto filas={3} />}
        {usuarios?.length === 0 && (
          <EstadoVacio icono={<IconoUsuarios />}>No hay cuentas con estos filtros.</EstadoVacio>
        )}
        <ul className="flex flex-col gap-2">
          {usuarios?.map((usuario, i) => (
            <li
              key={usuario.id}
              className="entrada rounded-xl border border-slate-200 bg-white p-4 shadow-xs transition-shadow hover:shadow-md"
              style={{ "--retraso": `${Math.min(i, 8) * 30}ms` } as React.CSSProperties}
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <span
                    aria-hidden="true"
                    className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-sm font-semibold ${
                      usuario.estado === "activo"
                        ? "bg-marca-100 text-marca-700"
                        : "bg-slate-100 text-slate-500"
                    }`}
                  >
                    {usuario.nombre.trim().charAt(0).toUpperCase() || "?"}
                  </span>
                  <div>
                    <p className="font-medium text-tinta">{usuario.nombre}</p>
                    <p className="text-sm text-slate-600">
                      {usuario.correo} · {ETIQUETAS_ROL[usuario.rol]}
                    </p>
                  </div>
                  <Insignia tono={usuario.estado === "activo" ? "verde" : "gris"}>
                    {ETIQUETAS_ESTADO[usuario.estado]}
                  </Insignia>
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
                    <Boton
                      variante="secundario"
                      onClick={() => cambiarEstado(usuario, "desactivar")}
                    >
                      Desactivar
                    </Boton>
                  )}
                  <Boton variante="peligro" onClick={() => eliminar(usuario)}>
                    Eliminar
                  </Boton>
                </div>
              </div>
              {editando === usuario.id && (
                <div className="mt-4 animate-aparecer border-t border-slate-100 pt-4">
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
