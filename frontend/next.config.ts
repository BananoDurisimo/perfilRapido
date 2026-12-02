import type { NextConfig } from "next";

const nextConfig: NextConfig = {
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
