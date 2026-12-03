"use client";

/**
 * Postulación a una vacante (T21: RF-11). Muestra los errores de postulación duplicada,
 * sin hoja de vida o vacante no disponible (PROJECT_SPEC.md 18).
 */

import Link from "next/link";
import { useState } from "react";

import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Boton, Spinner } from "@/components/ui";
import { api, ErrorApi, mensajeDeError } from "@/lib/api";
import { useTexto } from "@/lib/useTexto";

type Estado =
  | { tipo: "inicial" }
  | { tipo: "enviando" }
  | { tipo: "postulado" }
  | { tipo: "error"; codigo: string; mensaje: string };

export function BotonPostulacion({ vacanteId }: { vacanteId: number }) {
  const t = useTexto();
  const [estado, setEstado] = useState<Estado>({ tipo: "inicial" });

  async function postularme() {
    setEstado({ tipo: "enviando" });
    try {
      await api("/candidato/postulaciones", { metodo: "POST", cuerpo: { vacante_id: vacanteId } });
      setEstado({ tipo: "postulado" });
    } catch (e) {
      setEstado({
        tipo: "error",
        codigo: e instanceof ErrorApi ? e.codigo : "ERROR",
        mensaje: mensajeDeError(e),
      });
    }
  }

  if (estado.tipo === "postulado") {
    return (
      <Aviso tipo="exito">
        {t("Te postulaste a esta vacante. Puedes seguir su estado en")}{" "}
        <Link href="/postulaciones" className="underline">
          {t("Mis postulaciones")}
        </Link>
        .
      </Aviso>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      {estado.tipo === "error" && (
        <Aviso tipo="error">
          {t(estado.mensaje)}{" "}
          {estado.codigo === "SIN_HOJA_DE_VIDA" && (
            <Link href="/perfil" className="underline">
              {t("Cargar mi hoja de vida")}
            </Link>
          )}
          {estado.codigo === "POSTULACION_DUPLICADA" && (
            <Link href="/postulaciones" className="underline">
              {t("Ver mis postulaciones")}
            </Link>
          )}
        </Aviso>
      )}
      <Boton
        onClick={postularme}
        disabled={estado.tipo === "enviando" || estado.tipo === "error"}
        className="self-start px-5 py-2.5"
      >
        {estado.tipo === "enviando" && <Spinner />}
        <TextoFijo>{estado.tipo === "enviando" ? "Enviando postulación…" : "Postularme"}</TextoFijo>
      </Boton>
    </div>
  );
}
