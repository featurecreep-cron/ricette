import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { type ApiResponse, apiFetch } from "./fetcher";

interface Call {
  path: string;
  method: string;
  headers: Headers;
  body: string | null;
}

function setBase(href: string | null): void {
  document.head.querySelectorAll("base").forEach((b) => b.remove());
  if (href === null) return;
  const base = document.createElement("base");
  base.setAttribute("href", href);
  document.head.appendChild(base);
}

function recordingServer(calls: Call[], status = 200, body: unknown = { status: "ok" }): void {
  vi.stubGlobal("fetch", async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    calls.push({
      path: new URL(request.url).pathname,
      method: request.method,
      headers: request.headers,
      body: init?.body === undefined || init.body === null ? null : String(init.body),
    });
    return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
  });
}

beforeEach(() => {
  document.cookie = "csrftoken=token-from-cookie; path=/";
});

afterEach(() => {
  vi.unstubAllGlobals();
  setBase(null);
});

describe("generated API calls go through apiFetch", () => {
  it("api_calls_resolve_under_the_subpath", async () => {
    setBase("/ricette/");
    const calls: Call[] = [];
    recordingServer(calls);

    const response = await apiFetch<ApiResponse<{ status: string }>>("/api/health", { method: "GET" });

    expect(calls.map((c) => c.path)).toEqual(["/ricette/api/health"]);
    expect(response.status).toBe(200);
    expect(response.data).toEqual({ status: "ok" });
  });

  it("api_calls_resolve_at_root_for_a_root_url", async () => {
    setBase("/");
    const calls: Call[] = [];
    recordingServer(calls);

    await apiFetch("/api/health", { method: "GET" });

    expect(calls.map((c) => c.path)).toEqual(["/api/health"]);
  });

  it("unsafe_requests_carry_the_csrf_token_and_safe_ones_do_not", async () => {
    setBase("/");
    const calls: Call[] = [];
    recordingServer(calls);

    await apiFetch("/api/household", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: "Rossi" }),
    });
    await apiFetch("/api/household/members", { method: "GET" });

    const [post, get] = calls;
    expect(post?.method).toBe("POST");
    expect(post?.headers.get("X-CSRFToken")).toBe("token-from-cookie");
    expect(post?.body).toBe(JSON.stringify({ name: "Rossi" }));
    expect(get?.method).toBe("GET");
    expect(get?.headers.get("X-CSRFToken")).toBeNull();
  });

  it("an_error_status_resolves_with_its_status_and_body", async () => {
    setBase("/");
    const calls: Call[] = [];
    recordingServer(calls, 400, { detail: "That name is taken" });

    const response = await apiFetch<ApiResponse<{ detail: string }>>("/api/household", { method: "POST" });

    expect(response.status).toBe(400);
    expect(response.data).toEqual({ detail: "That name is taken" });
  });
});
