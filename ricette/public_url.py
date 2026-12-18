"""The app's own address, derived from the single PUBLIC_URL setting.

Every host, origin, cookie flag, sub-path and generated link the app uses comes from
here and from nothing else: the app never takes its address from request headers.
"""

from dataclasses import dataclass
from urllib.parse import urlsplit


class PublicUrlError(ValueError):
    """PUBLIC_URL is missing or is not an absolute http(s) URL."""


@dataclass(frozen=True)
class PublicUrl:
    scheme: str
    host: str
    port: int | None
    path_prefix: str
    """Always starts and ends with "/"; "/" when the app is served at the root."""

    @property
    def origin(self) -> str:
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"{self.scheme}://{host}" + (f":{self.port}" if self.port is not None else "")

    @property
    def url(self) -> str:
        return self.origin + self.path_prefix


@dataclass(frozen=True)
class DerivedSettings:
    allowed_hosts: list[str]
    csrf_trusted_origins: list[str]
    secure_cookies: bool
    cookie_path: str
    force_script_name: str | None
    static_url: str


def parse_public_url(value: str | None) -> PublicUrl:
    if not value:
        raise PublicUrlError("PUBLIC_URL is not set; set it to the address users reach ricette at")
    try:
        parts = urlsplit(value.strip())
        port = parts.port
    except ValueError as err:
        raise PublicUrlError(f"PUBLIC_URL {value!r} is not a valid URL: {err}") from err
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise PublicUrlError(f"PUBLIC_URL {value!r} must be an absolute http:// or https:// URL")
    if parts.query or parts.fragment or parts.username or parts.password:
        raise PublicUrlError(f"PUBLIC_URL {value!r} must not carry credentials, a query or a fragment")
    default_port = 443 if parts.scheme == "https" else 80
    path = parts.path.strip("/")
    return PublicUrl(
        scheme=parts.scheme,
        host=parts.hostname,
        port=None if port in (None, default_port) else port,
        path_prefix=f"/{path}/" if path else "/",
    )


def derive_settings(public_url: PublicUrl) -> DerivedSettings:
    prefix = public_url.path_prefix
    return DerivedSettings(
        allowed_hosts=[public_url.host],
        csrf_trusted_origins=[public_url.origin],
        secure_cookies=public_url.scheme == "https",
        cookie_path=prefix,
        force_script_name=prefix.rstrip("/") or None,
        static_url=f"{prefix}static/",
    )


def absolute_link(public_url: PublicUrl, path: str) -> str:
    """The absolute URL of an app path given relative to the app root, e.g. "diagnostics/"."""
    return public_url.url + path.lstrip("/")
