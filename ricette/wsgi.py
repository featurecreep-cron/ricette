import os
from collections.abc import Callable, Iterable
from typing import Any

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ricette.settings")

WSGIApp = Callable[[dict[str, Any], Callable[..., Any]], Iterable[bytes]]


def mount_at_prefix(app: WSGIApp, prefix: str) -> WSGIApp:
    """Serve `app` under PUBLIC_URL's sub-path, as proxies forward the full path unchanged.

    The sub-path moves from PATH_INFO to SCRIPT_NAME, which is how Django learns its
    script prefix; requests outside the sub-path get 404.
    """
    mount = prefix.rstrip("/")
    if not mount:
        return app

    def mounted(environ: dict[str, Any], start_response: Callable[..., Any]) -> Iterable[bytes]:
        path = environ.get("PATH_INFO", "")
        if path == mount or path.startswith(mount + "/"):
            environ["SCRIPT_NAME"] = mount
            environ["PATH_INFO"] = path[len(mount):] or "/"
            return app(environ, start_response)
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return [f"Not found: ricette is served under {prefix}\n".encode()]

    return mounted


def _application() -> WSGIApp:
    from django.conf import settings

    django_app = get_wsgi_application()
    return mount_at_prefix(django_app, settings.PUBLIC_URL.path_prefix)


application = _application()
