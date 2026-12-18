import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";

// The server as an anonymous visitor sees it, with or without SMTP configured.
function anonymousServer(emailEnabled: boolean): typeof fetch {
  return async (input: RequestInfo | URL) => {
    const path = new URL(input instanceof Request ? input.url : String(input), "http://localhost").pathname;
    const json = (status: number, body: unknown) =>
      new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
    if (path === "/api/instance") return json(200, { signup_open: false, email_enabled: emailEnabled });
    if (path === "/api/me") return json(401, { detail: "Unauthorized" });
    if (path.endsWith("/auth/session")) {
      return json(401, { status: 401, data: { flows: [{ id: "login" }] }, meta: { is_authenticated: false } });
    }
    return json(404, { detail: "Not Found" });
  };
}

async function signInPage(emailEnabled: boolean): Promise<HTMLElement> {
  vi.stubGlobal("fetch", anonymousServer(emailEnabled));
  window.history.pushState({}, "", "/sign-in");
  const container = document.createElement("div");
  document.body.appendChild(container);
  await act(async () => {
    createRoot(container).render(<App basePath="/" />);
  });
  for (let i = 0; i < 100 && !container.querySelector("input[type=password]"); i++) {
    await act(async () => {
      await new Promise((resolve) => setTimeout(resolve, 20));
    });
  }
  return container;
}

function links(container: HTMLElement): string[] {
  return [...container.querySelectorAll("a, button")].map((e) => e.textContent?.trim() ?? "");
}

describe("self-service password reset in the browser app", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    document.body.innerHTML = "";
  });

  it("sign_in_offers_no_password_reset_without_smtp", async () => {
    const page = await signInPage(false);

    expect(page.querySelector("input[type=email]")).not.toBeNull();
    expect(page.querySelector("input[type=password]")).not.toBeNull();
    expect(links(page)).toContain("Sign in");
    expect(links(page)).not.toContain("Forgot your password?");
  });

  it("sign_in_offers_password_reset_with_smtp", async () => {
    const page = await signInPage(true);

    expect(page.querySelector("input[type=password]")).not.toBeNull();
    expect(links(page)).toContain("Forgot your password?");
  });
});
