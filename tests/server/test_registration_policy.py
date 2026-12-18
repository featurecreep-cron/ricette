"""Registration: the first account on a fresh install is free; after that, sign-up is refused
unless the operator opens registration (REGISTRATION_OPEN=true). A missing, empty or
unrecognised value keeps it closed.

These run the real app with the operator's environment, so the setting is read the way an
install reads it.
"""

import http.cookiejar
import json
import urllib.error
import urllib.request
from collections.abc import Iterator

import pytest

from tests.live import RunningApp, app_env, free_port, fresh_database, running_app

AUTH = "/api/auth/browser/v1"
PUBLIC_URL_FOR = "http://127.0.0.1:{port}/"


class LiveBrowser:
    """A cookie-keeping HTTP client that sends the CSRF token, as the browser app does."""

    def __init__(self, port: int) -> None:
        self.base = f"http://127.0.0.1:{port}"
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.opener.open(self.base + "/", timeout=10).read()

    def _csrf(self) -> str:
        return next(c.value for c in self.jar if c.name == "csrftoken" and c.value is not None)

    def post(self, path: str, body: dict[str, str]) -> int:
        request = urllib.request.Request(
            self.base + path,
            data=json.dumps(body).encode(),
            method="POST",
            headers={"Content-Type": "application/json", "X-CSRFToken": self._csrf(), "Origin": self.base},
        )
        try:
            with self.opener.open(request, timeout=10) as response:
                return int(response.status)
        except urllib.error.HTTPError as err:
            return err.code

    def sign_up(self, email: str) -> int:
        return self.post(f"{AUTH}/auth/signup", {"email": email, "password": "correct-horse-battery-staple-41"})


@pytest.fixture
def app_with_registration(request: pytest.FixtureRequest) -> Iterator[RunningApp]:
    """The app on a fresh database, with REGISTRATION_OPEN set to the parameter (None: unset)."""
    value: str | None = request.param
    port = free_port()
    with fresh_database() as db_url:
        env = app_env(PUBLIC_URL_FOR.format(port=port), db_url, port)
        env.pop("REGISTRATION_OPEN", None)
        if value is not None:
            env["REGISTRATION_OPEN"] = value
        with running_app(env) as app:
            app.wait_until_serving("/api/openapi.json", {}, timeout=60)
            yield app


@pytest.mark.parametrize("app_with_registration", [None], indirect=True)
def test_the_first_account_on_a_fresh_install_can_sign_up(app_with_registration: RunningApp) -> None:
    assert LiveBrowser(app_with_registration.port).sign_up("first@example.org") == 200


@pytest.mark.parametrize("app_with_registration", ["false"], indirect=True)
def test_sign_up_is_refused_after_the_first_account_while_registration_is_closed(
    app_with_registration: RunningApp,
) -> None:
    assert LiveBrowser(app_with_registration.port).sign_up("first@example.org") == 200

    assert LiveBrowser(app_with_registration.port).sign_up("second@example.org") == 403


@pytest.mark.parametrize("app_with_registration", ["true"], indirect=True)
def test_sign_up_succeeds_after_the_operator_opens_registration(app_with_registration: RunningApp) -> None:
    assert LiveBrowser(app_with_registration.port).sign_up("first@example.org") == 200

    assert LiveBrowser(app_with_registration.port).sign_up("second@example.org") == 200


@pytest.mark.parametrize(
    "app_with_registration", [None, "", "maybe", "ture"], indirect=True,
    ids=["missing", "empty", "maybe", "misspelt"],
)
def test_a_missing_or_unclear_registration_setting_leaves_registration_closed(
    app_with_registration: RunningApp,
) -> None:
    assert LiveBrowser(app_with_registration.port).sign_up("first@example.org") == 200

    assert LiveBrowser(app_with_registration.port).sign_up("second@example.org") == 403
