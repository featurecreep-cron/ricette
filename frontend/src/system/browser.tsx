// Drives the real browser app in jsdom the way a person does (typing into labelled fields,
// clicking buttons and links), against a live server. The fetch installed here keeps cookies
// in jsdom's own cookie jar, as a browser does: the server's HttpOnly session cookie is sent
// with requests but stays invisible to document.cookie, while the CSRF cookie is readable.
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { assert, inject, vi } from "vitest";

import { App } from "../App";

declare module "vitest" {
  export interface ProvidedContext {
    servers: Record<string, string>;
  }
}

interface CookieJarLike {
  getCookieStringSync(url: string): string;
  setCookieSync(cookie: string, url: string): unknown;
}

interface JsdomLike {
  cookieJar: CookieJarLike;
  reconfigure(options: { url?: string }): void;
}

declare const jsdom: JsdomLike;

/** Points the page at the named live install and gives it a cookie-keeping fetch. */
export function useInstall(name: string): string {
  const url = inject("servers")[name];
  if (!url) throw new Error(`no test server named ${name}`);
  jsdom.reconfigure({ url });
  const realFetch = globalThis.fetch;
  vi.stubGlobal("fetch", async (input: RequestInfo | URL, init?: RequestInit) => {
    const request = new Request(input, init);
    const headers = new Headers(request.headers);
    const cookies = jsdom.cookieJar.getCookieStringSync(request.url);
    if (cookies) headers.set("Cookie", cookies);
    const body = request.method === "GET" || request.method === "HEAD" ? undefined : await request.arrayBuffer();
    const response = await realFetch(request.url, { method: request.method, headers, body, redirect: "manual" });
    for (const cookie of response.headers.getSetCookie()) jsdom.cookieJar.setCookieSync(cookie, request.url);
    return response;
  });
  return url;
}

export class Page {
  private root: Root | null = null;
  readonly container: HTMLElement;

  constructor() {
    this.container = document.createElement("div");
    document.body.appendChild(this.container);
  }

  async open(path = "/"): Promise<void> {
    window.history.pushState({}, "", path);
    await act(async () => {
      this.root = createRoot(this.container);
      this.root.render(<App basePath="/" />);
    });
  }

  async close(): Promise<void> {
    await act(async () => this.root?.unmount());
    this.container.remove();
  }

  text(): string {
    return this.container.textContent ?? "";
  }

  /** Waits until `find` returns a value, failing with what the page showed if it never does. */
  async waitFor<T>(what: string, find: () => T | null | undefined | false, timeoutMs = 15_000): Promise<T> {
    const deadline = Date.now() + timeoutMs;
    for (;;) {
      const found = find();
      if (found) return found;
      if (Date.now() > deadline) {
        assert.fail(`expected ${what}; the page shows: ${this.text() || "(nothing)"}`);
      }
      await act(async () => {
        await new Promise((resolve) => setTimeout(resolve, 50));
      });
    }
  }

  async waitForText(text: string): Promise<void> {
    await this.waitFor(`the text "${text}"`, () => this.text().includes(text));
  }

  field(label: string): HTMLInputElement | null {
    for (const element of this.container.querySelectorAll("label")) {
      if (element.textContent?.trim() !== label) continue;
      const input = element.htmlFor
        ? this.container.querySelector<HTMLInputElement>(`#${CSS.escape(element.htmlFor)}`)
        : element.querySelector("input");
      if (input) return input;
    }
    return null;
  }

  control(name: string): HTMLElement | null {
    for (const element of this.container.querySelectorAll<HTMLElement>("button, a")) {
      if (element.textContent?.trim() === name) return element;
    }
    return null;
  }

  async fill(label: string, value: string): Promise<void> {
    const input = await this.waitFor(`a field labelled "${label}"`, () => this.field(label));
    await act(async () => {
      const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set;
      setter?.call(input, value);
      input.dispatchEvent(new Event("input", { bubbles: true }));
    });
  }

  async click(name: string): Promise<void> {
    const element = await this.waitFor(`a button or link "${name}"`, () => this.control(name));
    await act(async () => {
      element.click();
    });
  }
}
