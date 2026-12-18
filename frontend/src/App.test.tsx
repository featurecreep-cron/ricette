import { act } from "react";
import { createRoot } from "react-dom/client";
import { describe, expect, it } from "vitest";

import { App } from "./App";

describe("the start page", () => {
  it("start_page_names_the_app", async () => {
    const container = document.createElement("div");
    await act(async () => {
      createRoot(container).render(<App basePath="/ricette/" />);
    });

    expect(container.querySelector("h1")?.textContent).toBe("ricette");
  });
});
