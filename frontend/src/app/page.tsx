"use client";

import Link from "next/link";

import { BotonIdioma } from "@/components/BotonIdioma";
import { BotonTema } from "@/components/BotonTema";
import {
  IconoCheck,
  IconoChispa,
  IconoDocumento,
  IconoEscudo,
  IconoFlecha,
  IconoMaletin,
  IconoSubir,
  IconoUsuarios,
  Marca,
} from "@/components/iconos";
import { CarruselVacantes } from "@/features/vacancies/components/CarruselVacantes";
import { useTexto } from "@/lib/useTexto";

const PASOS = [
  {
    Icono: IconoSubir,
    titulo: "Cargue su hoja de vida",
    texto: "PDF o DOCX. Extraemos su perfil profesional y descartamos los datos sensibles.",
  },
  {
    Icono: IconoMaletin,
    titulo: "Postúlese a vacantes",
    texto: "Busque por cargo o habilidad y postúlese con un clic. Siga el estado en un solo lugar.",
  },
  {
    Icono: IconoChispa,
    titulo: "Revisión explicada",
    texto: "El reclutador ve un análisis con criterios claros y decide. Nunca decide el sistema.",
  },
];

const CARACTERISTICAS = [
  {
    Icono: IconoDocumento,
    titulo: "Para candidatos",
    texto:
      "Cree su cuenta, cargue su hoja de vida y postúlese a vacantes. Vea el estado de cada postulación en un solo lugar.",
  },
  {
    Icono: IconoUsuarios,
    titulo: "Para reclutadores",
    texto:
      "Publique vacantes y revise cada postulación con un análisis explicado. La decisión siempre es suya.",
  },
  {
    Icono: IconoEscudo,
    titulo: "Privacidad primero",
    texto:
      "El análisis usa el perfil anonimizado, sin datos de contacto ni atributos protegidos, conforme a la Ley 1581.",
  },
];

const retraso = (ms: number) => ({ "--retraso": `${ms}ms` }) as React.CSSProperties;

/** Vista previa decorativa del panel del reclutador (no es interactiva). */
function VistaPrevia() {
  const t = useTexto();
  const filas = [
    { inicial: "V", nombre: "Valentina R.", nivel: "Coincidencia alta", tono: "emerald" },
    { inicial: "S", nombre: "Santiago M.", nivel: "Coincidencia media", tono: "amber" },
    { inicial: "M", nombre: "Mateo J.", nivel: "Coincidencia baja", tono: "slate" },
  ] as const;
  const tonos = {
    emerald: "bg-emerald-50 text-emerald-700 ring-emerald-200",
    amber: "bg-amber-50 text-amber-800 ring-amber-200",
    slate: "bg-slate-100 text-slate-600 ring-slate-200",
  };
  return (
    <div aria-hidden="true" className="relative">
      <div className="absolute -inset-6 -z-10 rounded-[2rem] bg-gradient-to-br from-marca-200/60 via-superficie to-emerald-100/60 blur-2xl" />
      <div className="animate-flotar overflow-hidden rounded-2xl border border-slate-200/80 bg-superficie shadow-2xl shadow-marca-900/10">
        <div className="flex items-center gap-1.5 border-b border-slate-100 bg-slate-50/80 px-4 py-3">
          <span className="h-2.5 w-2.5 rounded-full bg-red-300" />
          <span className="h-2.5 w-2.5 rounded-full bg-amber-300" />
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-300" />
          <span className="ml-3 text-xs font-medium text-slate-500">{t("Postulaciones")}</span>
        </div>
        <div className="p-5">
          <p className="font-titulos text-sm font-semibold text-tinta">{t("Analista de datos")}</p>
          <p className="text-xs text-slate-500">{t("3 postulaciones · ordenadas por fecha")}</p>
          <ul className="mt-4 flex flex-col gap-2.5">
            {filas.map((fila) => (
              <li
                key={fila.nombre}
                className="flex items-center gap-3 rounded-xl border border-slate-100 px-3 py-2.5"
              >
                <span className="flex h-8 w-8 items-center justify-center rounded-full bg-marca-100 text-xs font-semibold text-enlace-fuerte">
                  {fila.inicial}
                </span>
                <span className="flex-1 text-sm font-medium text-slate-800">{fila.nombre}</span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[0.7rem] font-semibold ring-1 ring-inset ${tonos[fila.tono]}`}
                >
                  {t(fila.nivel)}
                </span>
              </li>
            ))}
          </ul>
          <div className="mt-4 rounded-xl bg-marca-50 p-3 text-xs leading-relaxed text-enlace-fuerte">
            <span className="font-semibold">{t("Explicación:")}</span>{" "}
            {t("cumple SQL y Power BI; tiene 3 años de experiencia frente a 2 requeridos.")}
          </div>
        </div>
      </div>
      <div className="absolute -bottom-5 -left-5 hidden items-center gap-2 rounded-xl border border-slate-200/80 bg-superficie px-3.5 py-2.5 text-xs font-semibold text-slate-700 shadow-lg sm:flex">
        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
          <IconoCheck className="h-3.5 w-3.5" />
        </span>
        {t("Decisión humana")}
      </div>
    </div>
  );
}

/** Página de inicio: presentación y acceso para candidatos y para el equipo de selección. */
export default function HomePage() {
  const t = useTexto();
  return (
    <div className="flex flex-1 flex-col">
      <header className="sticky top-0 z-30 border-b border-slate-200/60 bg-superficie/80 backdrop-blur-lg">
        <div className="mx-auto flex w-full max-w-6xl items-center justify-between gap-2 px-4 py-2.5 sm:py-3">
          <Link href="/" className="flex items-center gap-2.5 rounded-xl">
            <Marca className="h-9 w-9 shrink-0" />
            <span className="font-titulos text-lg font-semibold text-tinta max-[439px]:sr-only">
              PerfilRápido
            </span>
          </Link>
          <nav aria-label={t("Acceso")} className="flex items-center gap-1.5 sm:gap-2">
            <BotonIdioma />
            <BotonTema />
            <Link
              href="/login"
              className="inline-flex min-h-11 items-center rounded-xl px-3 text-sm font-semibold whitespace-nowrap text-slate-700 transition-colors hover:bg-slate-100 sm:min-h-10 sm:px-4"
            >
              {t("Iniciar sesión")}
            </Link>
            <Link
              href="/registro"
              className="hidden min-h-10 items-center rounded-xl bg-marca-700 px-4 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-marca-800 sm:inline-flex"
            >
              {t("Crear cuenta")}
            </Link>
          </nav>
        </div>
      </header>

      <main className="relative isolate flex-1 overflow-hidden">
        <div
          aria-hidden="true"
          className="cuadricula-clara absolute inset-x-0 top-0 -z-10 h-[40rem] [mask-image:linear-gradient(to_bottom,black,transparent)]"
        />
        <div
          aria-hidden="true"
          className="absolute top-0 left-1/2 -z-10 h-[32rem] w-[56rem] -translate-x-1/2 rounded-full bg-gradient-to-b from-marca-200/50 to-transparent blur-3xl"
        />

        <section className="mx-auto grid max-w-6xl items-center gap-12 px-4 pt-10 pb-16 sm:pt-14 lg:grid-cols-2 lg:gap-14 lg:pt-20 lg:pb-20">
          <div className="text-center lg:text-left">
            <span className="entrada inline-flex items-center gap-1.5 rounded-full border border-marca-200 bg-superficie px-3 py-1 text-xs font-semibold text-enlace-fuerte shadow-xs">
              <IconoChispa className="h-3.5 w-3.5" />
              {t("Análisis con IA, decisión humana")}
            </span>
            <h1
              className="entrada mt-6 bg-gradient-to-br from-marca-950 via-marca-800 to-marca-600 bg-clip-text text-4xl font-bold text-transparent min-[400px]:text-5xl sm:text-6xl dark:from-white dark:via-marca-400 dark:to-marca-500"
              style={retraso(60)}
            >
              PerfilRápido
            </h1>
            <p
              className="entrada mt-4 font-titulos text-xl font-medium text-tinta sm:text-2xl"
              style={retraso(110)}
            >
              {t("Selección de personal más rápida, justa y explicada.")}
            </p>
            <p
              className="entrada mx-auto mt-4 max-w-xl text-base leading-relaxed text-slate-600 sm:text-lg lg:mx-0"
              style={retraso(160)}
            >
              {t(
                "Postúlate a vacantes con tu hoja de vida. El reclutador revisa cada postulación con un análisis anonimizado y explicado; la decisión siempre es humana.",
              )}
            </p>
            <div
              className="entrada mt-8 flex flex-col justify-center gap-3 sm:flex-row sm:flex-wrap lg:justify-start"
              style={retraso(220)}
            >
              <Link
                href="/registro"
                className="group inline-flex min-h-12 items-center justify-center gap-2 rounded-xl bg-marca-700 px-6 font-semibold text-white shadow-lg shadow-marca-900/20 transition-all duration-200 hover:bg-marca-800 hover:shadow-xl"
              >
                {t("Crear cuenta de candidato")}
                <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
              </Link>
              <Link
                href="/login"
                className="inline-flex min-h-12 items-center justify-center rounded-xl border border-slate-300 bg-superficie px-6 font-semibold text-slate-800 shadow-xs transition-colors duration-200 hover:border-marca-300 hover:bg-marca-50"
              >
                {t("Iniciar sesión")}
              </Link>
            </div>
          </div>
          <div className="entrada mx-auto w-full max-w-md" style={retraso(280)}>
            <VistaPrevia />
          </div>
        </section>

        <CarruselVacantes />

        <section
          aria-labelledby="titulo-pasos"
          className="border-y border-slate-200/70 bg-superficie"
        >
          <div className="mx-auto max-w-6xl px-4 py-16">
            <h2
              id="titulo-pasos"
              className="text-center text-2xl font-semibold text-tinta sm:text-3xl"
            >
              {t("Cómo funciona")}
            </h2>
            <ol className="mt-10 grid gap-6 md:grid-cols-3">
              {PASOS.map(({ Icono, titulo, texto }, i) => (
                <li key={titulo} className="entrada relative" style={retraso(120 + i * 90)}>
                  <div className="flex items-center gap-3">
                    <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-marca-700 text-white shadow-md shadow-marca-900/20">
                      <Icono />
                    </span>
                    <span className="font-titulos text-sm font-semibold text-enlace">
                      {t("Paso {numero}", { numero: i + 1 })}
                    </span>
                  </div>
                  <h3 className="mt-4 text-lg font-semibold text-tinta">{t(titulo)}</h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{t(texto)}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section
          aria-label={t("Características")}
          className="mx-auto grid max-w-6xl gap-5 px-4 py-16 md:grid-cols-3"
        >
          {CARACTERISTICAS.map(({ Icono, titulo, texto }, i) => (
            <article
              key={titulo}
              className="entrada rounded-2xl border border-slate-200/80 bg-superficie p-4 sm:p-6 shadow-[0_1px_2px_rgb(15_42_61/0.04)] transition-all duration-200 hover:-translate-y-0.5 hover:border-marca-200 hover:shadow-lg hover:shadow-marca-900/[0.06]"
              style={retraso(120 + i * 80)}
            >
              <span className="inline-flex rounded-xl bg-marca-50 p-2.5 text-enlace ring-1 ring-marca-100">
                <Icono />
              </span>
              <h2 className="mt-4 text-base font-semibold text-tinta">{t(titulo)}</h2>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{t(texto)}</p>
            </article>
          ))}
        </section>

        <section className="mx-auto max-w-6xl px-4 pb-20">
          <div className="cuadricula panel-marca relative overflow-hidden rounded-3xl bg-gradient-to-br from-marca-900 via-marca-800 to-marca-600 px-5 py-10 text-center text-white shadow-xl sm:px-8 sm:py-12 shadow-marca-900/20">
            <h2 className="text-2xl font-semibold sm:text-3xl">{t("¿Listo para postularte?")}</h2>
            <p className="mx-auto mt-3 max-w-lg text-marca-100">
              {t("Cree su cuenta gratis, cargue su hoja de vida y empiece a postularse hoy.")}
            </p>
            <Link
              href="/registro"
              className="group mt-7 inline-flex min-h-12 items-center gap-2 rounded-xl bg-white px-6 font-semibold text-marca-900 shadow-lg transition-all duration-200 hover:bg-marca-50"
            >
              {t("Crear mi cuenta")}
              <IconoFlecha className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
          </div>
        </section>
      </main>

      <footer className="border-t border-slate-200 bg-superficie">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-6 text-xs text-slate-500">
          <span className="flex items-center gap-2">
            <Marca className="h-6 w-6" />
            {t("© PerfilRápido. Apoyo a la selección con decisión humana.")}
          </span>
          <Link href="/politica-de-datos" className="font-medium hover:text-enlace hover:underline">
            {t("Política de tratamiento de datos")}
          </Link>
        </div>
      </footer>
    </div>
  );
}
