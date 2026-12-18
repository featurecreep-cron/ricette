"""`docker compose up` with the repository's compose.yaml serves the app at PUBLIC_URL, keeps its secret key
on the app's data volume, and keeps the diagnostics page off unless the operator enables it."""

import json

import pytest

from tests.system.stack import Stack, fetch, published_port, stack

pytestmark = pytest.mark.docker


@pytest.mark.parametrize("prefix", ["/", "/ricette/"], ids=["root", "subpath"])
def test_compose_up_serves_the_start_page_and_openapi_at_public_url(image: str, prefix: str) -> None:
    port = published_port()
    origin = f"http://localhost:{port}"
    with stack(f"{origin}{prefix}", RICETTE_PORT=str(port)) as s:
        page = fetch(f"{origin}{prefix}")
        spec = fetch(f"{origin}{prefix}api/openapi.json")
        services = set(s.compose("ps", "--services", "--status", "running").stdout.split())

    assert services == {"app", "db"}
    assert page.status == 200
    assert f'<base href="{prefix}">' in page.body
    assert '<div id="root">' in page.body
    assert spec.status == 200
    assert "openapi" in json.loads(spec.body)


PRINT_KEY = "import django; django.setup(); from django.conf import settings; print(settings.SECRET_KEY)"


def _running_key(s: Stack) -> str:
    return s.compose("exec", "-T", "app", "python", "-c", PRINT_KEY).stdout.strip()


def _recreate_app(s: Stack) -> None:
    s.compose("up", "--detach", "--no-build", "--wait", "--force-recreate", "app")


def test_compose_up_without_a_secret_key_generates_one_on_the_data_volume_and_reuses_it(image: str) -> None:
    port = published_port()
    origin = f"http://localhost:{port}"
    with stack(f"{origin}/", RICETTE_PORT=str(port), SECRET_KEY=None) as s:
        assert fetch(f"{origin}/api/openapi.json").status == 200
        first = _running_key(s)
        stored = s.compose("exec", "-T", "app", "cat", "/app/data/secret_key").stdout.strip()

        _recreate_app(s)
        assert fetch(f"{origin}/api/openapi.json").status == 200
        after_recreate = _running_key(s)

        supplied = Stack(s.project, s.files, {**s.env, "SECRET_KEY": "operator-supplied-key"})
        _recreate_app(supplied)
        assert fetch(f"{origin}/api/openapi.json").status == 200
        overridden = _running_key(supplied)

    assert first and first == stored
    assert after_recreate == first
    assert overridden == "operator-supplied-key"


def test_compose_up_keeps_the_diagnostics_page_off_unless_enabled(image: str) -> None:
    port = published_port()
    origin = f"http://localhost:{port}"
    with stack(f"{origin}/", RICETTE_PORT=str(port)) as s:
        off = fetch(f"{origin}/diagnostics/")
        on_env = Stack(s.project, s.files, {**s.env, "DIAGNOSTICS_ENABLED": "true"})
        _recreate_app(on_env)
        on = fetch(f"{origin}/diagnostics/")

    assert off.status == 404
    assert on.status == 200
    assert f'data-field="public-url">{origin}/<' in on.body
