import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Assets are referenced relative to index.html, which the server serves with a <base> of
// PUBLIC_URL's sub-path, so one build works under any sub-path.
export default defineConfig({
  base: "./",
  plugins: [react()],
  build: { outDir: "dist", emptyOutDir: true },
  test: {
    // Only read when a run asks for coverage. Generated code and the tests themselves are left out.
    coverage: {
      provider: "v8",
      reporter: ["text", "lcov"],
      include: ["src/**"],
      exclude: ["src/api/generated.ts", "src/**/*.test.*", "src/system/**"],
      thresholds: { lines: 90 },
    },
    projects: [
      {
        extends: true,
        test: {
          name: "dom",
          environment: "jsdom",
          include: ["src/**/*.test.{ts,tsx}"],
          exclude: ["src/build.test.ts", "src/system/**"],
        },
      },
      // System tests: the browser app, rendered in jsdom, against the real server on a fresh
      // database (system/globalSetup.mjs starts it; it needs Python and PostgreSQL).
      {
        extends: true,
        test: {
          name: "system",
          environment: "jsdom",
          include: ["src/system/**/*.test.{ts,tsx}"],
          globalSetup: ["system/globalSetup.mjs"],
          testTimeout: 60_000,
          hookTimeout: 120_000,
        },
      },
      // The build test loads this config and its plugins, which need Node's own globals.
      { extends: true, test: { name: "build", environment: "node", include: ["src/build.test.ts"] } },
    ],
  },
});
