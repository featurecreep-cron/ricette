/** The fetch every generated API function goes through (orval's mutator; see orval.config.ts). */

import { appBasePath, csrfToken } from "./client";

/** What a generated API function resolves to: the HTTP status, the decoded body and the headers. */
export interface ApiResponse<T> {
  status: number;
  data: T;
  headers: Headers;
}

const NO_BODY = new Set([204, 205, 304]);

function decode(text: string): unknown {
  if (!text) return undefined;
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

/**
 * Sends `url` (an API path such as "/api/health") to the server under the app's own sub-path on
 * the page's origin, with Django's CSRF token on unsafe methods. Every HTTP status resolves, error
 * statuses included; only a network failure rejects.
 */
export async function apiFetch<T>(url: string, options: RequestInit = {}): Promise<T> {
  // Absolute, because fetch's Request rejects relative URLs outside a browsing context.
  const target = new URL(appBasePath(document).replace(/\/$/, "") + url, globalThis.location.origin);
  const headers = new Headers(options.headers);
  const method = (options.method ?? "GET").toUpperCase();
  if (method !== "GET" && method !== "HEAD") headers.set("X-CSRFToken", csrfToken(document));
  const response = await fetch(target, { ...options, method, headers, credentials: "same-origin" });
  const data = NO_BODY.has(response.status) ? undefined : decode(await response.text());
  const result: ApiResponse<unknown> = { status: response.status, data, headers: response.headers };
  return result as T;
}

/**
 * The body of a response whose status is not 2xx, or undefined for a success. The generated types
 * describe only the success responses the OpenAPI document declares, so errors are read through this.
 */
export function errorOf(response: { status: number; data?: unknown }): unknown {
  if (response.status >= 200 && response.status < 300) return undefined;
  return response.data ?? {};
}

/** The body of a 2xx response, or undefined for any other status. */
export function dataOf<T>(response: { status: number; data: T }): T | undefined {
  return errorOf(response) === undefined ? response.data : undefined;
}
