import { afterEach, beforeAll, describe, expect, it } from "vitest";

import { Page, useInstall } from "./browser";

describe("an owner manages a member's access, through the browser app", () => {
  let page: Page;

  beforeAll(() => {
    useInstall("reissue");
  });

  afterEach(async () => {
    await page.close();
  });

  it("the_owner_is_told_when_a_member_cannot_be_added_and_reissues_a_temporary_password_that_works", async () => {
    page = new Page();
    await page.open("/");

    await page.click("Create an account");
    await page.fill("Email", "ada@example.org");
    await page.fill("Password", "correct-horse-battery-staple-41");
    await page.click("Sign up");
    await page.fill("Household name", "The Lovelaces");
    await page.click("Create household");
    await page.click("Members");

    await page.fill("Name", "Byron");
    await page.fill("Email", "byron@example.org");
    await page.fill("Temporary password", "temporary-pass-9917");
    await page.click("Add member");
    await page.waitForText("byron@example.org");

    // The same address a second time is refused, and the owner is told.
    await page.fill("Name", "Byron again");
    await page.fill("Email", "byron@example.org");
    await page.fill("Temporary password", "temporary-pass-9917");
    await page.click("Add member");
    await page.waitFor("an error", () => page.container.querySelector("[role=alert]"));
    expect(page.container.querySelectorAll("li").length).toBeGreaterThan(0);
    expect(page.text()).not.toContain("Byron again (");

    await page.fill("New temporary password for Byron", "reissued-pass-2204");
    await page.click("Issue temporary password");
    await page.waitFor("a notice", () => page.container.querySelector("[role=status]"));

    await page.click("Sign out");
    await page.waitFor("the sign-in form", () => page.control("Sign in"));

    // The first temporary password no longer works; the reissued one does, and must be replaced.
    await page.fill("Email", "byron@example.org");
    await page.fill("Password", "temporary-pass-9917");
    await page.click("Sign in");
    await page.waitFor("an error", () => page.container.querySelector("[role=alert]"));

    await page.fill("Password", "reissued-pass-2204");
    await page.click("Sign in");
    await page.waitFor("the new-password form", () => page.field("Current password"));
  });
});
