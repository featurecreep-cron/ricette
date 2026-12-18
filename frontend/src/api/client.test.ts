import { describe, expect, it } from "vitest";

import { appBasePath } from "./client";

function docWithBase(href: string): Document {
  const doc = document.implementation.createHTMLDocument("ricette");
  const base = doc.createElement("base");
  base.setAttribute("href", href);
  doc.head.appendChild(base);
  return doc;
}

describe("the browser app's address", () => {
  it("app_base_path_is_the_server_declared_subpath", () => {
    expect(appBasePath(docWithBase("/ricette/"))).toBe("/ricette/");
  });

  it("app_base_path_is_root_when_served_at_root", () => {
    expect(appBasePath(docWithBase("/"))).toBe("/");
  });

  it("app_base_path_falls_back_to_root_without_a_base", () => {
    expect(appBasePath(document.implementation.createHTMLDocument("x"))).toBe("/");
  });
});
