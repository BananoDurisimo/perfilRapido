"use client";

/** Botones para ingresar con un clic a las cuentas de demostración. */

import { Spinner } from "@/components/ui";
import {
  CANDIDATOS_DEMO,
  CONTRASENA_DEMO,
  RECLUTADORES_DEMO,
  type CuentaDemo,
} from "@/features/auth/cuentasDemo";
import { useTexto } from "@/lib/useTexto";

type Props = {
  /** Correo de la cuenta que está ingresando, para mostrar su spinner. */
  ingresando: string | null;
  onIngresar: (correo: string, contrasena: string) => void;
};

function Grupo({
  titulo,
  cuentas,
  ingresando,
  onIngresar,
}: Props & { titulo: string; cuentas: CuentaDemo[] }) {
  const t = useTexto();
  return (
    <div>
      <h3 className="mb-2 text-xs font-medium tracking-wide text-slate-500 uppercase">
        {t(titulo)}
      </h3>
      <ul className="grid gap-2 min-[420px]:grid-cols-2">
        {cuentas.map((cuenta) => (
          <li key={cuenta.correo}>
            <button
              type="button"
              disabled={ingresando !== null}
              onClick={() => onIngresar(cuenta.correo, CONTRASENA_DEMO)}
              aria-label={t("Ingresar como {nombre}", { nombre: cuenta.nombre })}
              className="flex w-full items-center gap-2.5 rounded-lg border border-slate-200 bg-superficie px-2.5 py-2 text-left transition-all duration-150 hover:-translate-y-px hover:border-marca-300 hover:bg-marca-50/50 hover:shadow-sm disabled:pointer-events-none disabled:opacity-60"
            >
              <span
                aria-hidden="true"
                className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-marca-100 text-xs font-semibold text-enlace"
              >
                {ingresando === cuenta.correo ? <Spinner /> : cuenta.nombre.charAt(0)}
              </span>
              <span className="min-w-0">
                <span className="block truncate text-sm font-medium text-slate-800">
                  {cuenta.nombre}
                </span>
                <span className="block truncate text-xs text-slate-500">{t(cuenta.detalle)}</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function AccesoRapido(props: Props) {
  const t = useTexto();
  return (
    <section aria-labelledby="titulo-acceso-rapido" className="mt-6 border-t border-slate-100 pt-5">
      <h2 id="titulo-acceso-rapido" className="text-sm font-semibold text-tinta">
        {t("Acceso rápido de demostración")}
      </h2>
      <p className="mt-0.5 mb-4 text-xs text-slate-500">
        {t("Cuentas ficticias para recorrer el aplicativo.")}
      </p>
      <div className="flex flex-col gap-4">
        <Grupo titulo={t("Reclutadores")} cuentas={RECLUTADORES_DEMO} {...props} />
        <Grupo titulo={t("Candidatos")} cuentas={CANDIDATOS_DEMO} {...props} />
      </div>
    </section>
  );
}
