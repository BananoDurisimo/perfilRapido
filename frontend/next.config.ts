import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  cacheComponents: true,
  // No generar AGENTS.md: las reglas del proyecto viven en CONSTITUTION.md y TASKS.md.
  agentRules: false,
  partialPrefetching: true,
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
