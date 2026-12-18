"""Each reference proxy config, run in front of the app, serves the root and a sub-path over
HTTPS, and the app sees the https scheme through a trusted proxy (on its diagnostics page, which
the test turns on)."""

import pytest

from tests.system.stack import fetch, published_port, stack
from tests.system.npm import configure_nginx_proxy_manager

pytestmark = pytest.mark.docker

PROXIES = ["caddy", "traefik", "nginx", "nginx-proxy-manager"]


@pytest.mark.parametrize("prefix", ["/", "/ricette/"], ids=["root", "subpath"])
@pytest.mark.parametrize("proxy", PROXIES)
def test_reference_proxy_serves_the_app_and_passes_the_scheme(image: str, proxy: str, prefix: str) -> None:
    port = published_port()
    public_url = f"https://localhost:{port}{prefix}"
    with stack(
        public_url, overlay=proxy, PROXY_HTTPS_PORT=str(port), RICETTE_PREFIX=prefix, DIAGNOSTICS_ENABLED="true"
    ) as s:
        if proxy == "nginx-proxy-manager":
            configure_nginx_proxy_manager(s)
        page = fetch(public_url)
        spec = fetch(f"{public_url}api/openapi.json")
        diagnostics = fetch(f"{public_url}diagnostics/")

    assert page.status == 200
    assert f'<base href="{prefix}">' in page.body
    assert spec.status == 200
    assert diagnostics.status == 200
    assert f'data-field="public-url">{public_url}<' in diagnostics.body
    assert 'data-field="request-scheme">https<' in diagnostics.body
    assert 'data-field="peer-trusted">yes<' in diagnostics.body
