import { describe, expect, it } from "vitest";

import config from "../vite.config";

describe("the browser app build", () => {
  it("build_references_assets_relative_to_index_html", () => {
    expect(config.base).toBe("./");
  });
});
