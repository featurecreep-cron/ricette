"""An in-process stand-in for the browser app: a session-cookie client that sends Django's CSRF
token on unsafe requests, reached over HTTPS through a listed proxy at PUBLIC_URL's host, and
helpers for the account (allauth headless, browser client) and household API calls it makes.
"""

import json
from typing import TYPE_CHECKING, Any

from django.test import Client

if TYPE_CHECKING:
    # Defined only in django-stubs: the test client's response type.
    from django.test.client import _MonkeyPatchedWSGIResponse as Response

AUTH = "/api/auth/browser/v1"
ORIGIN = "https://ricette.example"
STRONG = "correct-horse-battery-staple-41"


class Browser:
    def __init__(self, *, send_csrf: bool = True) -> None:
        self.client = Client(
            enforce_csrf_checks=True,
            REMOTE_ADDR="10.0.0.5",
            HTTP_HOST="ricette.example",
            HTTP_X_FORWARDED_PROTO="https",
            HTTP_ORIGIN=ORIGIN,
            HTTP_REFERER=f"{ORIGIN}/",
        )
        self.send_csrf = send_csrf
        # The start page sets the CSRF cookie, as it does for the real browser app.
        self.client.get("/")

    def _headers(self) -> dict[str, str]:
        if not self.send_csrf:
            return {}
        return {"X-CSRFToken": self.client.cookies["csrftoken"].value}

    def get(self, path: str, **params: Any) -> "Response":
        return self.client.get(path, params)

    def post(self, path: str, body: dict[str, Any] | None = None) -> "Response":
        return self.client.post(
            path, json.dumps(body or {}), content_type="application/json", headers=self._headers()
        )

    def delete(self, path: str) -> "Response":
        return self.client.delete(path, headers=self._headers())

    # Accounts (allauth headless, browser client).
    def sign_up(self, email: str, password: str = STRONG) -> "Response":
        return self.post(f"{AUTH}/auth/signup", {"email": email, "password": password})

    def sign_in(self, email: str, password: str = STRONG) -> "Response":
        return self.post(f"{AUTH}/auth/login", {"email": email, "password": password})

    def sign_out(self) -> "Response":
        return self.delete(f"{AUTH}/auth/session")

    def session(self) -> "Response":
        return self.get(f"{AUTH}/auth/session")

    def change_password(self, current: str, new: str) -> "Response":
        return self.post(f"{AUTH}/account/password/change", {"current_password": current, "new_password": new})

    # Households.
    def create_household(self, name: str) -> "Response":
        return self.post("/api/household", {"name": name})

    def create_member(self, name: str, email: str, temporary_password: str, **extra: Any) -> "Response":
        return self.post(
            "/api/household/members",
            {"name": name, "email": email, "temporary_password": temporary_password, **extra},
        )

    def reset_member_password(self, member_id: int, temporary_password: str) -> "Response":
        return self.post(
            f"/api/household/members/{member_id}/temporary-password", {"temporary_password": temporary_password}
        )


def is_authenticated(response: "Response") -> bool:
    return response.status_code == 200 and response.json()["meta"]["is_authenticated"] is True


def signed_up(email: str, password: str = STRONG) -> Browser:
    """A browser signed in to a new account (registration open or first account)."""
    browser = Browser()
    response = browser.sign_up(email, password)
    assert is_authenticated(response), response.content
    return browser


def owner_of(household: str, email: str) -> Browser:
    browser = signed_up(email)
    response = browser.create_household(household)
    assert response.status_code == 201, response.content
    return browser


def member_of(owner: Browser, name: str, email: str, temporary: str = "temporary-pass-9917",
              new: str = "member-chosen-pass-5531") -> Browser:
    """A member the owner created, signed in and past the first-sign-in password change."""
    response = owner.create_member(name, email, temporary)
    assert response.status_code == 201, response.content
    browser = Browser()
    assert is_authenticated(browser.sign_in(email, temporary))
    assert browser.change_password(temporary, new).status_code == 200
    return browser
