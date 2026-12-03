"use client";

/** Mi perfil (T22): hoja de vida, datos editables y eliminación de la cuenta. */

import Link from "next/link";
import { useEffect, useState } from "react";

import { IconoChispa, IconoFlecha } from "@/components/iconos";
import { TextoFijo } from "@/components/TextoFijo";
import { Aviso, Esqueleto, Titulo } from "@/components/ui";
import { CargaHojaDeVida } from "@/features/candidates/components/CargaHojaDeVida";
import { EdicionPerfil } from "@/features/candidates/components/EdicionPerfil";
import { EliminarCuenta } from "@/features/candidates/components/EliminarCuenta";
import { api, mensajeDeError } from "@/lib/api";
import type { Perfil } from "@/lib/esquemas";
import { useTexto } from "@/lib/useTexto";

const PASOS = [
  "Cargue su hoja de vida en PDF o DOCX.",
  "Revise los datos que extraemos.",
  "Vea primero las vacantes que más encajan con usted.",
];

/** Primer ingreso: explica por qué se empieza por la hoja de vida. */
function Bienvenida() {
  const t = useTexto();
  return (
    <section
      aria-labelledby="titulo-bienvenida"
      className="cuadricula panel-marca entrada overflow-hidden rounded-2xl bg-gradient-to-br from-marca-900 via-marca-800 to-marca-600 p-5 text-white shadow-lg shadow-marca-900/20 sm:p-7"
    >
      <h2 id="titulo-bienvenida" className="flex items-center gap-2 text-xl font-semibold">
        <IconoChispa className="h-5 w-5 text-marca-200" />
        {t("Empecemos por su hoja de vida")}
      </h2>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-marca-100">
        {t("Cargue su hoja de vida para poder postularse a vacantes.")}
      </p>
      <ol className="mt-5 grid gap-3 sm:grid-cols-3">
        {PASOS.map((paso, i) => (
          <li
            key={paso}
            className="entrada flex items-start gap-3 rounded-xl bg-white/10 p-3 text-sm ring-1 ring-white/15"
            style={{ "--retraso": `${150 + i * 90}ms` } as React.CSSProperties}
          >
            <span
              aria-hidden="true"
              className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-white text-xs font-bold text-marca-900"
            >
              {i + 1}
            </span>
            {t(paso)}
          </li>
        ))}
      </ol>
    </section>
  );
}

export function MiPerfil() {
  const t = useTexto();
  const [recienCargada, setRecienCargada] = useState(false);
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
          {!perfil.tiene_hoja_de_vida && <Bienvenida />}
          <CargaHojaDeVida
            onCargada={(nuevo) => {
              setPerfil(nuevo);
              setRecienCargada(true);
            }}
          />
          {recienCargada && (
            <div className="flex animate-aparecer flex-wrap items-center justify-between gap-3 rounded-2xl border border-emerald-200 bg-emerald-50 p-4 sm:px-6">
              <p className="text-sm font-medium text-emerald-800">
                {t("Ordenamos las vacantes según su perfil: las que más encajan van primero.")}
              </p>
              <Link
                href="/vacantes"
                className="group inline-flex min-h-11 items-center justify-center gap-1.5 rounded-xl bg-marca-700 px-4 text-sm font-semibold text-white shadow-sm transition-all hover:bg-marca-800 hover:shadow-md active:scale-[0.98] max-sm:w-full sm:min-h-10"
              >
                <TextoFijo>Ver vacantes para mi perfil</TextoFijo>
                <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
              </Link>
            </div>
          )}
          {perfil.tiene_hoja_de_vida && <EdicionPerfil perfil={perfil} onGuardado={setPerfil} />}
          <EliminarCuenta />
        </>
      )}
    </div>
  );
}
