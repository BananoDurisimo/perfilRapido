import { BotonIdioma } from "@/components/BotonIdioma";
import { BotonTema } from "@/components/BotonTema";
import { IconoEscudo } from "@/components/iconos";
import { Volver } from "@/components/ui";
import { T } from "@/components/T";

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
      <div className="flex items-center justify-between gap-3">
        <Volver href="/registro">
          <T>Volver al registro</T>
        </Volver>
        <div className="flex gap-2">
          <BotonIdioma />
          <BotonTema />
        </div>
      </div>
      <div className="mt-6 flex items-start gap-4">
        <span className="rounded-xl bg-marca-50 p-3 text-enlace">
          <IconoEscudo />
        </span>
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-tinta">
            <T>Política de tratamiento de datos personales</T>
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            <T>Versión 1.1 · Ley 1581 de 2012</T>
          </p>
        </div>
      </div>

      <div className="mt-8 flex flex-col gap-4 leading-relaxed">
        <section className="rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">
            <T>Finalidad</T>
          </h2>
          <p>
            <T>
              PerfilRápido trata sus datos para gestionar su cuenta, analizar su perfil profesional
              frente a las vacantes a las que se postula y permitir que el reclutador revise su
              postulación. El análisis es solo un apoyo: la decisión siempre la toma una persona.
            </T>
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">
            <T>Datos que tratamos</T>
          </h2>
          <p>
            <T>
              Nombre, correo, teléfono, contraseña (solo como hash), formación académica,
              experiencia laboral, certificaciones y habilidades. No pedimos ni guardamos origen
              étnico, color de piel, género, identidad u orientación sexual, edad, estado civil,
              embarazo, religión, opinión política, discapacidad, nacionalidad, fotografía ni
              dirección de residencia; si aparecen en su hoja de vida, se eliminan antes de guardar
              su perfil.
            </T>
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">
            <T>Hoja de vida y análisis con IA</T>
          </h2>
          <p>
            <T>
              El archivo original de su hoja de vida se elimina apenas se extrae la información.
              Para el análisis se envía al proveedor de IA (Anthropic) solo su información
              profesional, sin sus datos de contacto, sin su nombre y sin atributos protegidos. El
              proveedor no usa esos datos para entrenar modelos.
            </T>
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">
            <T>Sus derechos</T>
          </h2>
          <p>
            <T>
              Puede consultar, actualizar y rectificar sus datos desde &quot;Mi perfil&quot; y
              eliminar su cuenta en cualquier momento. Sus datos se eliminan también a los 12 meses
              de inactividad (sin iniciar sesión, editar su perfil ni postularse). Cada consulta,
              modificación y eliminación queda registrada en auditoría.
            </T>
          </p>
        </section>
        <section className="rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)]">
          <h2 className="mb-2 text-lg font-semibold text-tinta">
            <T>Seguridad</T>
          </h2>
          <p>
            <T>
              Usamos conexión cifrada (HTTPS), contraseñas con hash, acceso por rol y cifrado de la
              base de datos. Los correos de verificación, de recuperación y de resultado de sus
              postulaciones se envían con Brevo, que recibe su nombre, su correo y, en el resultado,
              el cargo y los datos del encuentro. Nunca recibe su hoja de vida.
            </T>
          </p>
        </section>
      </div>
    </main>
  );
}
