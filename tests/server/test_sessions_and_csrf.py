"""The session is an HttpOnly cookie, Secure when PUBLIC_URL is https://; unsafe API requests
need a valid CSRF token."""

import http.cookiejar
import json
import urllib.error
import urllib.request

import pytest
from django.contrib.auth import get_user_model

from tests.live import app_env, free_port, fresh_database, running_app
from tests.server.browser import AUTH, Browser, signed_up

pytestmark = pytest.mark.django_db


def _attributes(set_cookie: str) -> list[str]:
    return [a.strip().lower() for a in set_cookie.split(";")]


def test_the_session_cookie_is_httponly_and_secure_under_an_https_public_url() -> None:
    browser = Browser()
    browser.sign_up("ada@example.org")

    assert "sessionid" in browser.client.cookies
    session = browser.client.cookies["sessionid"]
    assert session.value
    assert session["httponly"] is True
    assert session["secure"] is True


def test_the_session_cookie_is_httponly_and_not_secure_under_an_http_public_url() -> None:
    port = free_port()
    with fresh_database() as db_url, running_app(app_env(f"http://127.0.0.1:{port}/", db_url, port)) as app:
        app.wait_until_serving("/api/openapi.json", {}, timeout=60)
        base = f"http://127.0.0.1:{port}"
        jar = http.cookiejar.CookieJar()
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
        opener.open(base + "/", timeout=10).read()
        csrf = next(c.value for c in jar if c.name == "csrftoken")
        request = urllib.request.Request(
            f"{base}{AUTH}/auth/signup",
            data=json.dumps({"email": "ada@example.org", "password": "correct-horse-battery-staple-41"}).encode(),
            method="POST",
            headers={"Content-Type": "application/json", "X-CSRFToken": str(csrf), "Origin": base},
        )
        try:
            with opener.open(request, timeout=10) as response:
                cookies = response.headers.get_all("Set-Cookie") or []
        except urllib.error.HTTPError as err:
            raise AssertionError(f"sign-up was refused: {err.code}") from err

    session = [c for c in cookies if c.startswith("sessionid=")]
    assert session, cookies
    attributes = _attributes(session[0])
    assert "httponly" in attributes
    assert "secure" not in attributes


def test_sign_up_without_a_csrf_token_is_refused() -> None:
    response = Browser(send_csrf=False).sign_up("ada@example.org")

    assert response.status_code == 403
    assert not get_user_model().objects.exists()


def test_sign_in_without_a_csrf_token_is_refused() -> None:
    signed_up("ada@example.org")
    browser = Browser(send_csrf=False)

    assert browser.sign_in("ada@example.org").status_code == 403
    assert browser.session().status_code == 401


def test_a_household_api_request_without_a_csrf_token_is_refused() -> None:
    browser = signed_up("ada@example.org")
    browser.send_csrf = False

    response = browser.create_household("The Lovelaces")

    assert response.status_code == 403
    browser.send_csrf = True
    assert browser.get("/api/household").status_code == 404


def test_a_household_api_request_with_a_wrong_csrf_token_is_refused() -> None:
    browser = signed_up("ada@example.org")

    response = browser.client.post(
        "/api/household", json.dumps({"name": "The Lovelaces"}), content_type="application/json",
        headers={"X-CSRFToken": "x" * 64},
    )

    assert response.status_code == 403
    assert browser.get("/api/household").status_code == 404
