"""The diagnostics page is off unless the operator enables it (DIAGNOSTICS_ENABLED=true); when on,
it shows the app's own URL and scheme and what it derived for the request, and nothing secret."""

import pytest
from django.test import Client, override_settings

from tests.live import app_env, free_port, fresh_database, running_app

HOST = {"Host": "ricette.example", "X-Forwarded-Proto": "https"}


def test_diagnostics_page_is_unreachable_by_default() -> None:
    response = Client().get("/diagnostics/", REMOTE_ADDR="10.1.2.3", HTTP_HOST="ricette.example")

    assert response.status_code == 404
    assert "diagnostics" not in response.content.decode().lower()


@override_settings(RICETTE_DIAGNOSTICS_ENABLED=True)
def test_diagnostics_page_shows_nothing_secret_when_enabled() -> None:
    from django.conf import settings

    response = Client().get("/diagnostics/", REMOTE_ADDR="10.1.2.3", HTTP_HOST="ricette.example")
    page = response.content.decode()

    assert response.status_code == 200
    assert settings.SECRET_KEY not in page
    assert "secret" not in page.lower()


@pytest.mark.parametrize(("value", "status"), [(None, 404), ("yes", 404), ("true", 200)])
def test_only_diagnostics_enabled_true_turns_the_page_on(value: str | None, status: int) -> None:
    with fresh_database() as db_url:
        env = app_env("https://ricette.example/", db_url, free_port())
        env.pop("DIAGNOSTICS_ENABLED", None)
        if value is not None:
            env["DIAGNOSTICS_ENABLED"] = value
        with running_app(env) as app:
            app.wait_until_serving("/api/openapi.json", HOST, timeout=60)
            response = app.get("/diagnostics/", HOST)

    assert response.status == status, app.log


@override_settings(RICETTE_DIAGNOSTICS_ENABLED=True)
def test_diagnostics_through_a_listed_proxy_shows_url_scheme_proxy_and_client() -> None:
    response = Client().get(
        "/diagnostics/",
        REMOTE_ADDR="10.1.2.3",
        HTTP_HOST="app:8000",
        HTTP_X_FORWARDED_HOST="ricette.example",
        HTTP_X_FORWARDED_PROTO="https",
        HTTP_X_FORWARDED_FOR="198.51.100.7",
    )
    page = response.content.decode()

    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/html")
    assert 'data-field="public-url">https://ricette.example/<' in page
    assert 'data-field="public-scheme">https<' in page
    assert 'data-field="request-scheme">https<' in page
    assert 'data-field="request-host">ricette.example<' in page
    assert 'data-field="peer">10.1.2.3<' in page
    assert 'data-field="peer-trusted">yes<' in page
    assert 'data-field="client-ip">198.51.100.7<' in page
    assert 'data-field="forwarded-for">198.51.100.7<' in page


@override_settings(RICETTE_DIAGNOSTICS_ENABLED=True)
def test_diagnostics_from_an_unlisted_address_shows_the_headers_were_ignored() -> None:
    response = Client().get(
        "/diagnostics/",
        REMOTE_ADDR="203.0.113.9",
        HTTP_HOST="ricette.example",
        HTTP_X_FORWARDED_PROTO="https",
        HTTP_X_FORWARDED_FOR="198.51.100.7",
    )
    page = response.content.decode()

    assert response.status_code == 200
    assert 'data-field="public-url">https://ricette.example/<' in page
    assert 'data-field="request-scheme">http<' in page
    assert 'data-field="peer-trusted">no<' in page
    assert 'data-field="client-ip">203.0.113.9<' in page
    assert 'data-field="forwarded-for">198.51.100.7 (ignored)<' in page


@override_settings(RICETTE_DIAGNOSTICS_ENABLED=True)
def test_diagnostics_page_is_not_cached() -> None:
    response = Client().get("/diagnostics/", REMOTE_ADDR="203.0.113.9", HTTP_HOST="ricette.example")

    assert "no-store" in response.get("Cache-Control", "")
