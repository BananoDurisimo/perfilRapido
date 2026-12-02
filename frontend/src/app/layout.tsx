import type { Metadata } from "next";
import { Open_Sans, Poppins } from "next/font/google";

import "./globals.css";

export const metadata: Metadata = {
  title: "PerfilRápido",
  description:
    "Apoyo al reclutador: análisis de perfiles frente a vacantes, con decisión siempre humana.",
};

// next/font descarga las fuentes al compilar y las sirve desde el propio sitio:
// el navegador no consulta servicios externos (privacidad) ni hay saltos de diseño.
const titulos = Poppins({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  variable: "--fuente-titulos",
  display: "swap",
});

const texto = Open_Sans({
  subsets: ["latin"],
  variable: "--fuente-texto",
  display: "swap",
});

/** Layout raíz de la aplicación. */
export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="es" className={`h-full antialiased ${titulos.variable} ${texto.variable}`}>
      <body className="flex min-h-full flex-col">{children}</body>
    </html>
  );
}
