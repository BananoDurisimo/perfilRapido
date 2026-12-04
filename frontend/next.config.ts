import type { NextConfig } from "next";

/**
 * Cabeceras de seguridad para todas las páginas:
 * - Nadie puede mostrar el sitio dentro de un iframe (clickjacking).
 * - Los enlaces con token (verificar correo, restablecer contraseña) no se filtran a otros
 *   sitios en la cabecera Referer.
 * - El navegador no adivina tipos de archivo y solo usa HTTPS.
 * La CSP no limita los scripts: Next.js inserta scripts en línea y exigir nonces obligaría
 * a renderizar todo en cada petición.
 */
const CABECERAS_SEGURIDAD = [
  {
    key: "Content-Security-Policy",
    value: "frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'",
  },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "same-origin" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Strict-Transport-Security", value: "max-age=31536000" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

const nextConfig: NextConfig = {
  async headers() {
    return [{ source: "/:path*", headers: CABECERAS_SEGURIDAD }];
  },
  cacheComponents: true,
  // No generar AGENTS.md: las reglas del proyecto viven en CONSTITUTION.md y TASKS.md.
  agentRules: false,
  partialPrefetching: true,
  experimental: {
    // Render conserva .next/cache entre despliegues y el caché de Turbopack servía la
    // hoja de estilos anterior (sin los colores de marca). Compilar siempre desde cero.
    turbopackFileSystemCacheForBuild: false,
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
