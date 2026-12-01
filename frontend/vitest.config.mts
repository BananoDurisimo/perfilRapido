import { fileURLToPath } from "node:url";

import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Pruebas unitarias y de componentes (Vitest + React Testing Library).
// Las pruebas de extremo a extremo con Playwright están en e2e/ y no se ejecutan aquí.
export default defineConfig({
  plugins: [react()],
  resolve: {
    // Mismo alias que tsconfig.json.
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
  },
});
