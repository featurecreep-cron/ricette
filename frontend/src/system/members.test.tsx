import { afterEach, beforeAll, describe, expect, it } from "vitest";

import { Page, useInstall } from "./browser";

describe("an owner adds a member, through the browser app", () => {
  let page: Page;

  beforeAll(() => {
    useInstall("members");
  });

  afterEach(async () => {
    await page.close();
  });

  it("the_owner_creates_a_member_who_signs_in_sets_a_password_and_sees_the_household", async () => {
    page = new Page();
    await page.open("/");

    // The first account on this install is the owner's.
    await page.click("Create an account");
    await page.fill("Email", "ada@example.org");
    await page.fill("Password", "correct-horse-battery-staple-41");
    await page.click("Sign up");
    await page.waitForText("Signed in as ada@example.org");

    await page.fill("Household name", "The Lovelaces");
    await page.click("Create household");
    await page.waitForText("The Lovelaces");

    await page.click("Members");
    await page.fill("Name", "Byron");
    await page.fill("Email", "byron@example.org");
    await page.fill("Temporary password", "temporary-pass-9917");
    await page.click("Add member");
    await page.waitForText("byron@example.org");

    await page.click("Sign out");
    await page.waitFor("the sign-in form", () => page.control("Sign in"));
    // Public registration is closed now that the first account exists.
    expect(page.control("Create an account")).toBeNull();

    await page.fill("Email", "byron@example.org");
    await page.fill("Password", "temporary-pass-9917");
    await page.click("Sign in");

    await page.fill("Current password", "temporary-pass-9917");
    await page.fill("New password", "member-chosen-pass-5531");
    await page.click("Set new password");
    await page.waitForText("Signed in as byron@example.org");
    await page.waitForText("The Lovelaces");
  });
});
