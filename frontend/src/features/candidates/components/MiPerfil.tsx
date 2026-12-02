"use client";

/** Mi perfil (T22): hoja de vida, datos editables y eliminación de la cuenta. */

import { useEffect, useState } from "react";

import { Aviso, Esqueleto, Titulo } from "@/components/ui";
import { CargaHojaDeVida } from "@/features/candidates/components/CargaHojaDeVida";
import { EdicionPerfil } from "@/features/candidates/components/EdicionPerfil";
import { EliminarCuenta } from "@/features/candidates/components/EliminarCuenta";
import { api, mensajeDeError } from "@/lib/api";
import type { Perfil } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

export function MiPerfil() {
  const t = useTexto();
  const [perfil, setPerfil] = useState<Perfil | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api<Perfil>("/candidato/perfil")
      .then(setPerfil)
      .catch((e) => setError(mensajeDeError(e)));
  }, []);

  return (
    <div className="flex flex-col gap-5">
      <Titulo descripcion={t("Su hoja de vida y los datos profesionales que verá el reclutador.")}>
        {t("Mi perfil")}
      </Titulo>
      {error && <Aviso tipo="error">{error}</Aviso>}
      {!error && !perfil && <Esqueleto filas={2} />}
      {perfil && (
        <>
          {!perfil.tiene_hoja_de_vida && (
            <Aviso tipo="info">
              {t("Cargue su hoja de vida para poder postularse a vacantes.")}
            </Aviso>
          )}
          <CargaHojaDeVida onCargada={setPerfil} />
          {perfil.tiene_hoja_de_vida && <EdicionPerfil perfil={perfil} onGuardado={setPerfil} />}
          <EliminarCuenta />
        </>
      )}
    </div>
  );
}
