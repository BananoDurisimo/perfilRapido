import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "PerfilRápido",
  description:
    "Apoyo al reclutador: análisis de perfiles frente a vacantes, con decisión siempre humana.",
};

/**
 * Layout raíz de la aplicación.
 *
 * Usa la fuente del sistema para no depender de descargas de fuentes externas.
 * Los layouts por rol se agregan en T19. Las props se tipan explícitamente para no depender
 * de los tipos que Next.js genera al ejecutarse (no existen en la integración continua).
 */
export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="es" className="h-full antialiased">
      <body className="flex min-h-full flex-col">{children}</body>
    </html>
  );
}
