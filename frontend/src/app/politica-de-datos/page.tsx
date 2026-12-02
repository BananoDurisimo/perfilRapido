import Link from "next/link";

import { IconoEscudo, IconoFlechaIzquierda } from "@/components/iconos";

export const metadata = { title: "Política de tratamiento de datos · PerfilRápido" };

/**
 * Política de tratamiento de datos personales (RF-01, Ley 1581 de 2012).
 *
 * Resume lo que establecen CONSTITUTION.md 6 y PROJECT_SPEC.md 15. La versión debe
 * coincidir con VERSION_POLITICA_DATOS del backend, que se registra al aceptar.
 * El texto definitivo lo aprueba el Responsable de datos y privacidad.
 */
export default function PoliticaDeDatos() {
  return (
    <main className="entrada mx-auto w-full max-w-3xl flex-1 px-4 py-10 text-slate-700">
      <Link
        href="/registro"
        className="group inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 transition-colors hover:text-marca-700"
      >
        <IconoFlechaIzquierda className="h-4 w-4 transition-transform group-hover:-translate-x-0.5" />
        Volver al registro
      </Link>
      <div className="mt-6 flex items-start gap-4">
        <span className="rounded-xl bg-marca-50 p-3 text-marca-600">
          <IconoEscudo />
        </span>
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-tinta">
            Política de tratamiento de datos personales
          </h1>
          <p className="mt-1 text-sm text-slate-500">Versión 1.0 · Ley 1581 de 2012</p>
        </div>
      </div>

      <div className="mt-8 flex flex-col gap-4 leading-relaxed">
        <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">Finalidad</h2>
          <p>
            PerfilRápido trata sus datos para gestionar su cuenta, analizar su perfil profesional
            frente a las vacantes a las que se postula y permitir que el reclutador revise su
            postulación. El análisis es solo un apoyo: la decisión siempre la toma una persona.
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">Datos que tratamos</h2>
          <p>
            Nombre, correo, teléfono, contraseña (solo como hash), formación académica, experiencia
            laboral, certificaciones y habilidades. No pedimos ni guardamos origen étnico, color de
            piel, género, identidad u orientación sexual, edad, estado civil, embarazo, religión,
            opinión política, discapacidad, nacionalidad, fotografía ni dirección de residencia; si
            aparecen en su hoja de vida, se eliminan antes de guardar su perfil.
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">Hoja de vida y análisis con IA</h2>
          <p>
            El archivo original de su hoja de vida se elimina apenas se extrae la información. Para
            el análisis se envía al proveedor de IA (Anthropic) solo su información profesional, sin
            sus datos de contacto, sin su nombre y sin atributos protegidos. El proveedor no usa
            esos datos para entrenar modelos.
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">Sus derechos</h2>
          <p>
            Puede consultar, actualizar y rectificar sus datos desde &quot;Mi perfil&quot; y
            eliminar su cuenta en cualquier momento. Sus datos se eliminan también a los 12 meses de
            inactividad (sin iniciar sesión, editar su perfil ni postularse). Cada consulta,
            modificación y eliminación queda registrada en auditoría.
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">Seguridad</h2>
          <p>
            Usamos conexión cifrada (HTTPS), contraseñas con hash, acceso por rol y cifrado de la
            base de datos. Los correos de verificación y recuperación se envían con Brevo, que solo
            recibe su nombre y su correo.
          </p>
        </section>
      </div>
    </main>
  );
}
