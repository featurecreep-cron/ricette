import { afterEach, beforeAll, describe, expect, it } from "vitest";

import { Page, useInstall } from "./browser";

describe("accounts on a fresh install, through the browser app", () => {
  let page: Page;

  beforeAll(() => {
    useInstall("accounts");
  });

  afterEach(async () => {
    await page.close();
  });

  it("a_person_signs_up_signs_out_and_signs_in_through_the_browser_app", async () => {
    page = new Page();
    await page.open("/");

    await page.click("Create an account");
    await page.fill("Email", "ada@example.org");
    await page.fill("Password", "correct-horse-battery-staple-41");
    await page.click("Sign up");
    await page.waitForText("Signed in as ada@example.org");

    await page.click("Sign out");
    await page.waitFor("the sign-in form", () => page.control("Sign in"));
    expect(page.text()).not.toContain("Signed in as");

    await page.fill("Email", "ada@example.org");
    await page.fill("Password", "correct-horse-battery-staple-41");
    await page.click("Sign in");
    await page.waitForText("Signed in as ada@example.org");
    await page.close();

    // The session is the server's: a fresh load of the app is still signed in.
    page = new Page();
    await page.open("/");
    await page.waitForText("Signed in as ada@example.org");
    expect(document.cookie).toContain("csrftoken=");
    expect(document.cookie).not.toContain("sessionid=");
  });
});
