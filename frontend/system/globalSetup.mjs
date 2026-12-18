// Starts the real server (gunicorn, on fresh PostgreSQL databases) for the browser app's system
// tests: one install per system test file, so each starts from a fresh install. The URLs are
// provided to the tests as `servers`.
import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

const REPO = fileURLToPath(new URL("../..", import.meta.url));
const INSTALLS = ["accounts", "members", "reissue"];

export default async function setup({ provide }) {
  const server = spawn("python", ["-m", "tests.browser_server", ...INSTALLS], {
    cwd: REPO,
    stdio: ["pipe", "pipe", "inherit"],
  });
  const servers = {};
  const lines = createInterface({ input: server.stdout });
  await new Promise((resolve, reject) => {
    server.on("exit", (code) => reject(new Error(`the test server exited with ${code}`)));
    lines.on("line", (line) => {
      const [word, name, url] = line.split(" ");
      if (word !== "READY") return;
      servers[name] = url;
      if (INSTALLS.every((n) => n in servers)) resolve();
    });
  });
  provide("servers", servers);
  return async () => {
    server.removeAllListeners("exit");
    const exited = new Promise((resolve) => server.on("exit", resolve));
    server.stdin.end();
    await exited;
  };
}
