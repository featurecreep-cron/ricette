"""Drive the real image and compose.yaml (plus a reference proxy overlay) with the Docker CLI."""

import json
import secrets
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from tests.live import free_port

REPO = Path(__file__).resolve().parent.parent.parent
IMAGE = "ricette:system-test"
PROXIES = REPO / "deploy" / "proxies"


def docker(*args: str, check: bool = True, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["docker", *args], cwd=REPO, env=env, check=check, capture_output=True, text=True)


def build_image() -> str:
    docker("build", "--tag", IMAGE, ".")
    return IMAGE


@dataclass
class Fetched:
    status: int
    body: str


def fetch(url: str, timeout: float = 60) -> Fetched:
    """GET `url`, retrying until something answers; TLS certificates are not verified."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    deadline = time.monotonic() + timeout
    last: Exception | None = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=5, context=context) as resp:
                return Fetched(resp.status, resp.read().decode())
        except urllib.error.HTTPError as err:
            if err.code < 500:
                return Fetched(err.code, err.read().decode())
            last = err
        except (urllib.error.URLError, ConnectionError, TimeoutError, ssl.SSLError) as err:
            last = err
        time.sleep(1)
    raise AssertionError(f"{url} did not answer within {timeout}s: {last}")


@dataclass
class Stack:
    project: str
    files: list[str]
    env: dict[str, str]

    def compose(self, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        flags = [a for f in self.files for a in ("-f", f)]
        return docker("compose", "-p", self.project, *flags, *args, check=check, env=self.env)

    def container(self, service: str) -> str:
        return self.compose("ps", "-q", service).stdout.strip()


@contextmanager
def stack(public_url: str, overlay: str | None = None, **env: str | None) -> Iterator[Stack]:
    """Bring up compose.yaml (plus a proxy overlay) with `env` over a working default environment;
    a variable given as None is left out of the environment entirely."""
    import os

    files = ["compose.yaml"] + ([str(PROXIES / overlay / "compose.yaml")] if overlay else [])
    certs = tempfile.TemporaryDirectory()
    full_env = {
        **os.environ,
        "RICETTE_IMAGE": IMAGE,
        "PUBLIC_URL": public_url,
        "SECRET_KEY": secrets.token_urlsafe(32),
        "POSTGRES_PASSWORD": secrets.token_urlsafe(16),
        "NPM_ADMIN_PASSWORD": secrets.token_urlsafe(16),
        "PROXY_CERT_DIR": self_signed_certificate(Path(certs.name)),
        **{k: v for k, v in env.items() if v is not None},
    }
    for name in [k for k, v in env.items() if v is None]:
        full_env.pop(name, None)
    s = Stack("ricette-st-" + secrets.token_hex(4), files, full_env)
    try:
        s.compose("up", "--detach", "--no-build", "--wait")
        yield s
    except subprocess.CalledProcessError as err:
        logs = s.compose("logs", check=False).stdout
        raise AssertionError(f"compose failed: {err.stderr}\n{logs}") from err
    finally:
        s.compose("down", "--volumes", "--remove-orphans", check=False)
        certs.cleanup()


def self_signed_certificate(directory: Path) -> str:
    """A self-signed certificate for localhost, as fullchain.pem and privkey.pem; returns the directory."""
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
            "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
            "-keyout", str(directory / "privkey.pem"), "-out", str(directory / "fullchain.pem"),
        ],
        check=True,
        capture_output=True,
    )
    for pem in directory.iterdir():
        pem.chmod(0o644)
    directory.chmod(0o755)
    return str(directory)


def published_port() -> int:
    return free_port()


def image_config(image: str) -> dict[str, object]:
    config: dict[str, object] = json.loads(docker("image", "inspect", image).stdout)[0]["Config"]
    return config
