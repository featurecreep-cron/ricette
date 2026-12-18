import { defineConfig } from "orval";

// The browser app's API client, generated from the server's OpenAPI document by
// scripts/generate-api-client, which supplies both paths. Every generated function calls
// apiFetch (src/api/fetcher.ts), which roots requests at the app's sub-path and adds the CSRF token.
const input = process.env.RICETTE_OPENAPI;
const output = process.env.RICETTE_API_CLIENT;
if (!input || !output) throw new Error("run scripts/generate-api-client, which sets RICETTE_OPENAPI and RICETTE_API_CLIENT");

export default defineConfig({
  ricette: {
    input: { target: input },
    output: {
      target: output,
      mode: "single",
      client: "fetch",
      override: { mutator: { path: "src/api/fetcher.ts", name: "apiFetch" } },
    },
  },
});
