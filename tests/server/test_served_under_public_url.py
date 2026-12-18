"""The running app serves its start page, assets, API and cookies under PUBLIC_URL's sub-path.

Requests come from 127.0.0.1, which these runs list as a trusted proxy, so the forwarded
protocol stands in for the operator's TLS-terminating proxy.
"""

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from tests.live import RunningApp, app_env, free_port, fresh_database, running_app


@dataclass(frozen=True)
class Case:
    public_url: str
    host: str
    scheme: str
    prefix: str


CASES = [
    Case("https://recipes.example.org/", "recipes.example.org", "https", "/"),
    Case("https://example.org/ricette/", "example.org", "https", "/ricette/"),
    Case("http://ricette.lan:8080/", "ricette.lan:8080", "http", "/"),
]


@pytest.fixture(scope="module", params=CASES, ids=["https-root", "https-subpath", "http"])
def served(request: pytest.FixtureRequest) -> Iterator[tuple[Case, RunningApp]]:
    case: Case = request.param
    with fresh_database() as db_url:
        with running_app(app_env(case.public_url, db_url, free_port())) as app:
            app.wait_until_serving(f"{case.prefix}api/openapi.json", headers(case), timeout=60)
            yield case, app


def headers(case: Case) -> dict[str, str]:
    return {"Host": case.host, "X-Forwarded-Proto": case.scheme}


def test_start_page_sets_its_base_to_the_subpath(served: tuple[Case, RunningApp]) -> None:
    case, app = served
    page = app.get(case.prefix, headers(case))

    assert page.status == 200
    assert f'<base href="{case.prefix}">' in page.text
    assert f'<meta name="ricette-api-base" content="{case.prefix}api">' in page.text


def test_start_page_assets_resolve_under_the_subpath(served: tuple[Case, RunningApp]) -> None:
    case, app = served
    page = app.get(case.prefix, headers(case))
    asset = re.search(r'src="\./(assets/[^"]+)"', page.text)
    assert asset, page.text

    assert app.get(f"{case.prefix}{asset.group(1)}", headers(case)).status == 200


def test_client_side_routes_serve_the_start_page(served: tuple[Case, RunningApp]) -> None:
    case, app = served
    page = app.get(f"{case.prefix}some/client/route", headers(case))

    assert page.status == 200
    assert f'<base href="{case.prefix}">' in page.text


def test_openapi_definition_and_api_are_served_under_the_same_origin(served: tuple[Case, RunningApp]) -> None:
    case, app = served
    spec = app.get(f"{case.prefix}api/openapi.json", headers(case))
    health = app.get(f"{case.prefix}api/health", headers(case))

    assert spec.status == 200
    assert "openapi" in json.loads(spec.body)
    assert health.status == 200
    assert json.loads(health.body) == {"status": "ok"}


def test_cookies_are_scoped_to_the_subpath_and_secure_only_over_https(served: tuple[Case, RunningApp]) -> None:
    case, app = served
    cookies = app.get(case.prefix, headers(case)).headers.get("set-cookie", [])
    csrf = [c for c in cookies if c.startswith("csrftoken=")]
    assert csrf, cookies
    attributes = [a.strip().lower() for a in csrf[0].split(";")]

    assert f"path={case.prefix}" in attributes
    assert ("secure" in attributes) is (case.scheme == "https")


def test_a_host_other_than_public_url_is_refused(served: tuple[Case, RunningApp]) -> None:
    case, app = served

    assert app.get(case.prefix, {"Host": "evil.example", "X-Forwarded-Proto": case.scheme}).status == 400


@pytest.mark.parametrize("served", [CASES[1]], indirect=True, ids=["https-subpath"])
def test_paths_outside_the_subpath_are_not_served(served: tuple[Case, RunningApp]) -> None:
    case, app = served

    assert app.get("/api/openapi.json", headers(case)).status == 404
