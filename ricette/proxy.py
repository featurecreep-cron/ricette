"""Forwarded headers are believed only when the request's peer is an operator-listed proxy.

From any other peer the X-Forwarded-* headers are removed before the rest of the app sees
them, so nothing downstream can be fooled by them. From a listed proxy they set the
request's scheme, host and client address; the host is still validated against
ALLOWED_HOSTS, which comes from PUBLIC_URL.
"""

import ipaddress
from collections.abc import Callable
from dataclasses import dataclass

from django.conf import settings
from django.http import HttpRequest, HttpResponse

Network = ipaddress.IPv4Network | ipaddress.IPv6Network

_FORWARDED_FOR = "HTTP_X_FORWARDED_FOR"
_FORWARDED_PROTO = "HTTP_X_FORWARDED_PROTO"
_FORWARDED_HOST = "HTTP_X_FORWARDED_HOST"
_ATTRIBUTE = "_ricette_proxy_view"


@dataclass(frozen=True)
class ProxyView:
    """What the app derived about the current request's route to it."""

    peer: str
    peer_is_trusted_proxy: bool
    client_ip: str
    scheme: str
    host: str
    forwarded_for: str | None
    forwarded_proto: str | None
    forwarded_host: str | None


def parse_trusted_proxies(value: str | None) -> list[Network]:
    networks: list[Network] = []
    for entry in (value or "").split(","):
        entry = entry.strip()
        if not entry:
            continue
        try:
            networks.append(ipaddress.ip_network(entry, strict=False))
        except ValueError as err:
            raise ValueError(f"TRUSTED_PROXIES entry {entry!r} is not an IP address or CIDR range") from err
    return networks


def _is_trusted(address: str, networks: list[Network]) -> bool:
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return False
    return any(ip in network for network in networks)


def _first(value: str | None) -> str | None:
    """The first entry of a comma-separated forwarded header, as proxies may append."""
    if value is None:
        return None
    first = value.split(",")[0].strip()
    return first or None


def proxy_view(request: HttpRequest) -> ProxyView | None:
    """The ProxyView the middleware attached to this request."""
    view = getattr(request, _ATTRIBUTE, None)
    return view if isinstance(view, ProxyView) else None


class TrustedProxyMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        meta = request.META
        networks: list[Network] = settings.RICETTE_TRUSTED_PROXIES
        peer = str(meta.get("REMOTE_ADDR", ""))
        forwarded_for = meta.pop(_FORWARDED_FOR, None)
        forwarded_proto = meta.pop(_FORWARDED_PROTO, None)
        forwarded_host = meta.pop(_FORWARDED_HOST, None)
        trusted = _is_trusted(peer, networks)
        client_ip = peer

        if trusted:
            if forwarded_for:
                # Walk from the nearest hop outwards; the first address that is not one of
                # our own proxies is the client. Addresses further left are client-supplied.
                for hop in reversed([h.strip() for h in forwarded_for.split(",") if h.strip()]):
                    client_ip = hop
                    if not _is_trusted(hop, networks):
                        break
                meta["REMOTE_ADDR"] = client_ip
            proto = (_first(forwarded_proto) or "").lower()
            if proto in ("http", "https"):
                meta["wsgi.url_scheme"] = proto
            host = _first(forwarded_host)
            if host:
                meta["HTTP_HOST"] = host
            # Keep the believed headers visible to code that reads them.
            for key, value in ((_FORWARDED_FOR, forwarded_for), (_FORWARDED_PROTO, forwarded_proto),
                               (_FORWARDED_HOST, forwarded_host)):
                if value is not None:
                    meta[key] = value

        setattr(
            request,
            _ATTRIBUTE,
            ProxyView(
                peer=peer,
                peer_is_trusted_proxy=trusted,
                client_ip=client_ip,
                scheme=str(meta.get("wsgi.url_scheme", "http")),
                host=str(meta.get("HTTP_HOST", meta.get("SERVER_NAME", ""))),
                forwarded_for=forwarded_for,
                forwarded_proto=forwarded_proto,
                forwarded_host=forwarded_host,
            ),
        )
        return self.get_response(request)
