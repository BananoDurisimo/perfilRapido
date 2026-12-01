import Link from "next/link";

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
    <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-10 text-slate-800">
      <Link href="/registro" className="text-sm text-indigo-700 underline">
        Volver al registro
      </Link>
      <h1 className="mt-4 text-2xl font-semibold text-slate-900">
        Política de tratamiento de datos personales
      </h1>
      <p className="mt-1 text-sm text-slate-500">Versión 1.0</p>

      <div className="mt-6 flex flex-col gap-5 leading-relaxed">
        <section>
          <h2 className="text-lg font-semibold">Finalidad</h2>
          <p>
            PerfilRápido trata sus datos para gestionar su cuenta, analizar su perfil profesional
            frente a las vacantes a las que se postula y permitir que el reclutador revise su
            postulación. El análisis es solo un apoyo: la decisión siempre la toma una persona.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold">Datos que tratamos</h2>
          <p>
            Nombre, correo, teléfono, contraseña (solo como hash), formación académica, experiencia
            laboral, certificaciones y habilidades. No pedimos ni guardamos origen étnico, color de
            piel, género, identidad u orientación sexual, edad, estado civil, embarazo, religión,
            opinión política, discapacidad, nacionalidad, fotografía ni dirección de residencia; si
            aparecen en su hoja de vida, se eliminan antes de guardar su perfil.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold">Hoja de vida y análisis con IA</h2>
          <p>
            El archivo original de su hoja de vida se elimina apenas se extrae la información. Para
            el análisis se envía al proveedor de IA (Anthropic) solo su información profesional, sin
            sus datos de contacto, sin su nombre y sin atributos protegidos. El proveedor no usa
            esos datos para entrenar modelos.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold">Sus derechos</h2>
          <p>
            Puede consultar, actualizar y rectificar sus datos desde &quot;Mi perfil&quot; y
            eliminar su cuenta en cualquier momento. Sus datos se eliminan también a los 12 meses de
            inactividad (sin iniciar sesión, editar su perfil ni postularse). Cada consulta,
            modificación y eliminación queda registrada en auditoría.
          </p>
        </section>
        <section>
          <h2 className="text-lg font-semibold">Seguridad</h2>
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
