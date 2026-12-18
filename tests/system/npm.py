"""Apply the Nginx Proxy Manager reference proxy host through NPM's API, as an operator would in its UI."""

import json
import secrets
import time
import urllib.error
import urllib.request
from pathlib import Path

from tests.system.stack import PROXIES, Stack

REFERENCE = PROXIES / "nginx-proxy-manager" / "proxy-host.json"


def _call(base: str, method: str, path: str, token: str | None = None, body: bytes | None = None,
          content_type: str = "application/json") -> dict[str, object]:
    headers = {"Content-Type": content_type}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"{base}{path}", data=body, method=method, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        result: dict[str, object] = json.loads(response.read() or b"{}")
        return result


def _multipart(files: dict[str, Path]) -> tuple[bytes, str]:
    boundary = secrets.token_hex(16)
    parts = []
    for field, path in files.items():
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{path.name}"\r\n'
            "Content-Type: application/x-pem-file\r\n\r\n".encode()
            + path.read_bytes()
            + b"\r\n"
        )
    return b"".join(parts) + f"--{boundary}--\r\n".encode(), f"multipart/form-data; boundary={boundary}"


def _admin_base(stack: Stack) -> str:
    published = stack.compose("port", "proxy", "81").stdout.strip()
    return f"http://127.0.0.1:{published.rsplit(':', 1)[1]}/api"


# NPM's own conf.d/default.conf holds a fallback HTTPS server named `localhost` that rejects every
# TLS handshake. It is loaded before the proxy hosts, so it would win for the test's host name; an
# operator's real domain never collides with it. Renaming that fallback leaves it the default
# server for unknown names while letting the proxy host below answer for `localhost`.
_RELEASE_LOCALHOST = (
    "sed -i 's/server_name localhost;/server_name localhost-npm-fallback.invalid;/' "
    "/etc/nginx/conf.d/default.conf && ! grep -q 'server_name localhost;' /etc/nginx/conf.d/default.conf"
)


def _release_localhost(stack: Stack) -> None:
    result = stack.compose("exec", "-T", "proxy", "sh", "-c", _RELEASE_LOCALHOST, check=False)
    assert result.returncode == 0, f"could not free the name localhost in NPM's default site: {result.stderr}"


def configure_nginx_proxy_manager(stack: Stack) -> None:
    base = _admin_base(stack)
    credentials = json.dumps(
        {"identity": stack.env.get("NPM_ADMIN_EMAIL", "admin@example.com"), "secret": stack.env["NPM_ADMIN_PASSWORD"]}
    ).encode()
    deadline = time.monotonic() + 120
    while True:
        try:
            token = str(_call(base, "POST", "/tokens", body=credentials)["token"])
            break
        except (urllib.error.URLError, ConnectionError, KeyError) as err:
            if time.monotonic() > deadline:
                raise AssertionError(f"Nginx Proxy Manager's API did not accept the admin login: {err}") from err
            time.sleep(2)
    # NPM's API answers only once its start-up has finished rewriting its nginx configuration.
    _release_localhost(stack)

    certificate = _call(base, "POST", "/nginx/certificates", token,
                        json.dumps({"provider": "other", "nice_name": "ricette system test"}).encode())
    cert_dir = Path(stack.env["PROXY_CERT_DIR"])
    body, content_type = _multipart(
        {"certificate": cert_dir / "fullchain.pem", "certificate_key": cert_dir / "privkey.pem"}
    )
    _call(base, "POST", f"/nginx/certificates/{certificate['id']}/upload", token, body, content_type)

    host = {k: v for k, v in json.loads(REFERENCE.read_text()).items() if not k.startswith("_")}
    host["certificate_id"] = certificate["id"]
    _call(base, "POST", "/nginx/proxy-hosts", token, json.dumps(host).encode())
