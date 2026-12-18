import re
from pathlib import Path

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.utils.html import escape, format_html
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie

from ricette.proxy import proxy_view
from ricette.public_url import PublicUrl

_HEAD = re.compile(r"<head(\s[^>]*)?>", re.IGNORECASE)


def _spa_index_html() -> str:
    index = Path(settings.RICETTE_SPA_DIR) / "index.html"
    try:
        return index.read_text(encoding="utf-8")
    except FileNotFoundError as err:
        raise Http404("the browser app is not built") from err


@never_cache
@ensure_csrf_cookie
def spa_index(request: HttpRequest, route: str = "") -> HttpResponse:
    """The browser app's start page, for its root and every client-side route.

    The build references its assets relative to the page, so the <base> set here to
    PUBLIC_URL's sub-path is what makes one build work under any sub-path.
    """
    public_url: PublicUrl = settings.PUBLIC_URL
    prefix = escape(public_url.path_prefix)
    injected = f'<base href="{prefix}">\n    <meta name="ricette-api-base" content="{prefix}api">'
    html, found = _HEAD.subn(lambda m: f"{m.group(0)}\n    {injected}", _spa_index_html(), count=1)
    if not found:
        html = injected + html
    return HttpResponse(html, content_type="text/html; charset=utf-8")


_DIAGNOSTICS = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>ricette diagnostics</title></head>
<body>
<h1>ricette diagnostics</h1>
<h2>What ricette believes its address is (from PUBLIC_URL)</h2>
<dl>
<dt>Public URL</dt><dd data-field="public-url">{public_url}</dd>
<dt>Scheme</dt><dd data-field="public-scheme">{public_scheme}</dd>
<dt>Sub-path</dt><dd data-field="public-subpath">{public_subpath}</dd>
</dl>
<h2>This request</h2>
<dl>
<dt>Scheme seen</dt><dd data-field="request-scheme">{request_scheme}</dd>
<dt>Host seen</dt><dd data-field="request-host">{request_host}</dd>
<dt>Connecting peer</dt><dd data-field="peer">{peer}</dd>
<dt>Peer is a trusted proxy</dt><dd data-field="peer-trusted">{peer_trusted}</dd>
<dt>Client IP</dt><dd data-field="client-ip">{client_ip}</dd>
<dt>X-Forwarded-For</dt><dd data-field="forwarded-for">{forwarded_for}</dd>
<dt>X-Forwarded-Proto</dt><dd data-field="forwarded-proto">{forwarded_proto}</dd>
<dt>X-Forwarded-Host</dt><dd data-field="forwarded-host">{forwarded_host}</dd>
</dl>
</body>
</html>
"""


@never_cache
def diagnostics(request: HttpRequest) -> HttpResponse:
    """What the app believes its URL and scheme are, and what it derived for this request.

    Unreachable (404, like any unknown page) unless the operator set DIAGNOSTICS_ENABLED=true.
    """
    if not settings.RICETTE_DIAGNOSTICS_ENABLED:
        raise Http404()
    public_url: PublicUrl = settings.PUBLIC_URL
    view = proxy_view(request)
    if view is None:
        raise RuntimeError("TrustedProxyMiddleware is not installed")
    suffix = "" if view.peer_is_trusted_proxy else " (ignored)"

    def received(value: str | None) -> str:
        return "(none)" if value is None else value + suffix

    body = format_html(
        _DIAGNOSTICS,
        public_url=public_url.url,
        public_scheme=public_url.scheme,
        public_subpath=public_url.path_prefix,
        request_scheme=view.scheme,
        request_host=view.host,
        peer=view.peer,
        peer_trusted="yes" if view.peer_is_trusted_proxy else "no",
        client_ip=view.client_ip,
        forwarded_for=received(view.forwarded_for),
        forwarded_proto=received(view.forwarded_proto),
        forwarded_host=received(view.forwarded_host),
    )
    return HttpResponse(body, content_type="text/html; charset=utf-8")
