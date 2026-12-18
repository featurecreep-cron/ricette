// The account screens that only matter once the install sends email: confirming an address,
// asking for a reset link and using one. The network is faked here; the server's side of each
// exchange is proved in tests/server/test_email_delivery.py.
import { afterEach, describe, expect, it, vi } from "vitest";

import { Page } from "./system/browser";

const AUTH = "/api/auth/browser/v1/";
const EMAIL = "ada@example.org";
const PASSWORD = "correct-horse-battery-staple-41";

interface Reply {
  status: number;
  body: unknown;
}

interface Sent {
  path: string;
  body: unknown;
}

const signedOut: Reply = { status: 401, body: { status: 401, data: { flows: [] }, meta: { is_authenticated: false } } };
const mustConfirm: Reply = {
  status: 401,
  body: { status: 401, data: { flows: [{ id: "verify_email", is_pending: true }] }, meta: { is_authenticated: false } },
};
const refused: Reply = { status: 400, body: { status: 400, errors: [{ message: "refused", code: "invalid" }] } };

/** An install with email on. `answers` maps an auth path to what the server says to a POST there. */
class Install {
  readonly sent: Sent[] = [];
  signedInAs: string | null = null;

  constructor(private readonly answers: Record<string, () => Reply>) {
    vi.stubGlobal("fetch", this.fetch);
  }

  private readonly fetch = async (input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> => {
    const path = new URL(String(input), "http://localhost").pathname;
    const reply = this.reply(path, init);
    return new Response(JSON.stringify(reply.body), {
      status: reply.status,
      headers: { "Content-Type": "application/json" },
    });
  };

  private reply(path: string, init: RequestInit): Reply {
    if (path === "/api/instance") return { status: 200, body: { signup_open: true, email_enabled: true } };
    if (path === "/api/me") {
      if (!this.signedInAs) return { status: 401, body: { detail: "Unauthorized" } };
      const household = { id: 1, name: "Home", role: "owner" };
      return { status: 200, body: { email: this.signedInAs, name: "", household, must_change_password: false } };
    }
    if (!path.startsWith(AUTH)) return { status: 404, body: { detail: "Not Found" } };
    const name = path.slice(AUTH.length);
    if (init.method === "POST") {
      this.sent.push({ path: name, body: JSON.parse(String(init.body)) });
      const answer = this.answers[name];
      if (!answer) throw new TypeError("network failure");
      return answer();
    }
    if (!this.signedInAs) return signedOut;
    const user = { id: 1, email: this.signedInAs };
    return { status: 200, body: { status: 200, data: { user }, meta: { is_authenticated: true } } };
  }
}

describe("the account screens of an install that sends email", () => {
  let page: Page;

  const notice = () => page.container.querySelector("[role=status]");
  const error = () => page.container.querySelector("[role=alert]");

  afterEach(async () => {
    await page.close();
    vi.unstubAllGlobals();
  });

  it("signing_up_asks_the_person_to_confirm_their_address", async () => {
    const install = new Install({ "auth/signup": () => mustConfirm });
    page = new Page();
    await page.open("/sign-up");

    await page.fill("Email", EMAIL);
    await page.fill("Password", PASSWORD);
    await page.click("Sign up");

    await page.waitFor("a notice", notice);
    expect(install.sent).toEqual([{ path: "auth/signup", body: { email: EMAIL, password: PASSWORD } }]);
    expect(page.text()).not.toContain(`Signed in as ${EMAIL}`);
  });

  it("signing_up_on_a_closed_install_is_refused_with_a_notice", async () => {
    new Install({ "auth/signup": () => ({ status: 403, body: { status: 403 } }) });
    page = new Page();
    await page.open("/sign-up");

    await page.fill("Email", EMAIL);
    await page.fill("Password", PASSWORD);
    await page.click("Sign up");

    await page.waitFor("a notice", notice);
    expect(page.field("Password")).not.toBeNull();
  });

  it("signing_in_before_confirming_asks_the_person_to_confirm", async () => {
    new Install({ "auth/login": () => mustConfirm });
    page = new Page();
    await page.open("/sign-in");

    await page.fill("Email", EMAIL);
    await page.fill("Password", PASSWORD);
    await page.click("Sign in");

    await page.waitFor("a notice", notice);
    expect(error()).toBeNull();
  });

  it("signing_in_while_the_server_is_unreachable_shows_an_error_and_keeps_the_form", async () => {
    new Install({});
    page = new Page();
    await page.open("/sign-in");

    await page.fill("Email", EMAIL);
    await page.fill("Password", PASSWORD);
    await page.click("Sign in");

    await page.waitFor("an error", error);
    expect(page.field("Password")).not.toBeNull();
  });

  it("asking_for_a_reset_link_sends_the_address_and_replaces_the_form_with_a_notice", async () => {
    const install = new Install({ "auth/password/request": () => ({ status: 200, body: { status: 200 } }) });
    page = new Page();
    await page.open("/forgot-password");

    await page.fill("Email", EMAIL);
    await page.click("Send reset link");

    await page.waitFor("a notice", notice);
    expect(install.sent).toEqual([{ path: "auth/password/request", body: { email: EMAIL } }]);
    expect(page.field("Email")).toBeNull();
  });

  it("a_reset_link_sets_the_new_password_and_returns_to_sign_in", async () => {
    const install = new Install({ "auth/password/reset": () => signedOut });
    page = new Page();
    await page.open("/reset-password/key-from-the-email");

    await page.fill("New password", PASSWORD);
    await page.click("Set new password");

    await page.waitFor("the sign-in form", () => page.control("Sign in"));
    expect(install.sent).toEqual([
      { path: "auth/password/reset", body: { key: "key-from-the-email", password: PASSWORD } },
    ]);
  });

  it("a_refused_reset_link_shows_an_error_and_keeps_the_form", async () => {
    new Install({ "auth/password/reset": () => refused });
    page = new Page();
    await page.open("/reset-password/stale-key");

    await page.fill("New password", PASSWORD);
    await page.click("Set new password");

    await page.waitFor("an error", error);
    expect(page.field("New password")).not.toBeNull();
  });

  it("confirming_the_emailed_link_signs_the_person_in", async () => {
    const install = new Install({
      "auth/email/verify": () => {
        install.signedInAs = EMAIL;
        const user = { id: 1, email: EMAIL };
        return { status: 200, body: { status: 200, data: { user }, meta: { is_authenticated: true } } };
      },
    });
    page = new Page();
    await page.open("/verify-email/key-from-the-email");

    await page.click("Confirm");

    await page.waitForText(`Signed in as ${EMAIL}`);
    expect(install.sent).toEqual([{ path: "auth/email/verify", body: { key: "key-from-the-email" } }]);
  });

  it("confirming_a_refused_link_leaves_the_person_signed_out_at_sign_in", async () => {
    new Install({ "auth/email/verify": () => refused });
    page = new Page();
    await page.open("/verify-email/stale-key");

    await page.click("Confirm");

    await page.waitFor("the sign-in form", () => page.control("Sign in"));
    expect(page.text()).not.toContain("Signed in as");
  });
});
