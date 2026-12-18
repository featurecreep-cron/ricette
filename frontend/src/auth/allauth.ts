// The browser app's side of allauth's headless API (browser client): the session cookie is
// HttpOnly and the server's; unsafe requests carry Django's CSRF token from its cookie.
import { appBasePath, csrfToken } from "../api/client";

export interface AuthUser {
  id: number;
  email: string;
  display?: string;
}

export interface AuthError {
  message: string;
  code?: string;
  param?: string;
}

export interface AuthResult {
  status: number;
  authenticated: boolean;
  user: AuthUser | null;
  pendingFlow: string | null;
  errors: AuthError[];
}

interface AuthBody {
  status?: number;
  data?: { user?: AuthUser; flows?: { id: string; is_pending?: boolean }[] };
  meta?: { is_authenticated?: boolean };
  errors?: AuthError[];
}

function endpoint(path: string): string {
  return new URL(`${appBasePath(document)}api/auth/browser/v1/${path}`, globalThis.location.origin).href;
}

async function call(method: "GET" | "POST" | "DELETE", path: string, body?: unknown): Promise<AuthResult> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (method !== "GET") headers["X-CSRFToken"] = csrfToken();
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const response = await globalThis.fetch(endpoint(path), {
    method,
    headers,
    credentials: "same-origin",
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  let parsed: AuthBody = {};
  try {
    parsed = (await response.json()) as AuthBody;
  } catch {
    parsed = {};
  }
  return {
    status: response.status,
    authenticated: parsed.meta?.is_authenticated === true,
    user: parsed.data?.user ?? null,
    pendingFlow: parsed.data?.flows?.find((f) => f.is_pending)?.id ?? null,
    errors: parsed.errors ?? (response.ok || response.status === 401 ? [] : [{ message: "Something went wrong." }]),
  };
}

export const auth = {
  session: () => call("GET", "auth/session"),
  signUp: (email: string, password: string) => call("POST", "auth/signup", { email, password }),
  signIn: (email: string, password: string) => call("POST", "auth/login", { email, password }),
  signOut: () => call("DELETE", "auth/session"),
  verifyEmail: (key: string) => call("POST", "auth/email/verify", { key }),
  requestPasswordReset: (email: string) => call("POST", "auth/password/request", { email }),
  resetPassword: (key: string, password: string) => call("POST", "auth/password/reset", { key, password }),
  changePassword: (current: string, next: string) =>
    call("POST", "account/password/change", { current_password: current, new_password: next }),
};
