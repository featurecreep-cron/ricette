"""Forwarded headers change the request's scheme, host and client IP only from a listed proxy.

tests/settings.py lists 10.0.0.0/8 as trusted and sets PUBLIC_URL to https://ricette.example/.
"""

from typing import Any

import pytest
from django.core.exceptions import DisallowedHost
from django.http import HttpRequest, HttpResponse
from django.test import RequestFactory

from ricette.proxy import ProxyView, TrustedProxyMiddleware, parse_trusted_proxies, proxy_view

FORWARDED = {
    "HTTP_X_FORWARDED_HOST": "ricette.example",
    "HTTP_X_FORWARDED_PROTO": "https",
    "HTTP_X_FORWARDED_FOR": "198.51.100.7",
}


def through_middleware(remote_addr: str, host: str = "ricette.example", **meta: Any) -> HttpRequest:
    seen: list[HttpRequest] = []

    def downstream(request: HttpRequest) -> HttpResponse:
        seen.append(request)
        return HttpResponse()

    request = RequestFactory().get("/", REMOTE_ADDR=remote_addr, HTTP_HOST=host, **meta)
    TrustedProxyMiddleware(downstream)(request)
    assert seen, "the middleware did not pass the request on"
    return seen[0]


def view_of(request: HttpRequest) -> ProxyView:
    view = proxy_view(request)
    assert view is not None, "the middleware attached no ProxyView"
    return view


def test_forwarded_headers_from_an_unlisted_address_change_nothing() -> None:
    request = through_middleware(
        "203.0.113.9", host="internal:8000", **{**FORWARDED, "HTTP_X_FORWARDED_HOST": "evil.example"}
    )
    view = view_of(request)

    assert request.scheme == "http"
    assert request.is_secure() is False
    assert request.META["REMOTE_ADDR"] == "203.0.113.9"
    assert view.client_ip == "203.0.113.9"
    assert view.peer_is_trusted_proxy is False
    assert view.scheme == "http"
    assert view.host == "internal:8000"
    for header in FORWARDED:
        assert header not in request.META, f"{header} from an untrusted peer reached the app"


def test_forwarded_headers_from_a_listed_proxy_are_honoured() -> None:
    request = through_middleware("10.1.2.3", host="app:8000", **FORWARDED)
    view = view_of(request)

    assert request.scheme == "https"
    assert request.is_secure() is True
    assert request.get_host() == "ricette.example"
    assert request.META["REMOTE_ADDR"] == "198.51.100.7"
    assert view.peer == "10.1.2.3"
    assert view.peer_is_trusted_proxy is True
    assert view.client_ip == "198.51.100.7"
    assert view.scheme == "https"
    assert view.host == "ricette.example"


def test_client_ip_is_the_nearest_untrusted_address_in_the_chain() -> None:
    request = through_middleware(
        "10.1.2.3", HTTP_X_FORWARDED_FOR="1.1.1.1, 198.51.100.7, 10.9.9.9", HTTP_X_FORWARDED_PROTO="https"
    )

    assert view_of(request).client_ip == "198.51.100.7"


def test_a_forwarded_host_from_a_listed_proxy_is_still_checked_against_public_url() -> None:
    request = through_middleware("10.1.2.3", HTTP_X_FORWARDED_HOST="evil.example")

    with pytest.raises(DisallowedHost):
        request.get_host()


def test_trusted_proxies_accepts_addresses_and_ranges() -> None:
    networks = parse_trusted_proxies("10.0.0.0/8, 172.18.0.5 ,fd00::/8")

    assert [str(n) for n in networks] == ["10.0.0.0/8", "172.18.0.5/32", "fd00::/8"]


def test_no_trusted_proxies_when_unset() -> None:
    assert parse_trusted_proxies(None) == []
    assert parse_trusted_proxies("") == []


def test_an_invalid_trusted_proxy_entry_is_rejected_by_name() -> None:
    with pytest.raises(ValueError, match="TRUSTED_PROXIES"):
        parse_trusted_proxies("10.0.0.0/8, not-an-address")
