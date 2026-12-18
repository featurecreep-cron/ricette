"""Run the real start-up command (wait, migrate, serve under gunicorn) as a child process."""

import os
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import psycopg

REPO = Path(__file__).resolve().parent.parent
SPA_FIXTURE = REPO / "tests" / "fixtures" / "spa"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port: int = s.getsockname()[1]
        return port


def _admin_url() -> str:
    return os.environ["DATABASE_URL"]


@contextmanager
def fresh_database() -> Iterator[str]:
    """An empty database on the test PostgreSQL server; yields its URL."""
    name = "ricette_" + secrets.token_hex(6)
    with psycopg.connect(_admin_url(), autocommit=True) as conn:
        conn.execute(f'CREATE DATABASE "{name}"')
    parts = urlsplit(_admin_url())
    try:
        yield urlunsplit(parts._replace(path="/" + name))
    finally:
        with psycopg.connect(_admin_url(), autocommit=True) as conn:
            conn.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')


@dataclass
class Response:
    status: int
    headers: dict[str, list[str]]
    body: bytes

    @property
    def text(self) -> str:
        return self.body.decode()


@dataclass
class RunningApp:
    process: subprocess.Popen[bytes]
    port: int
    _log: list[str] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def _pump(self) -> None:
        assert self.process.stdout is not None
        for raw in self.process.stdout:
            with self._lock:
                self._log.append(raw.decode(errors="replace"))

    @property
    def log(self) -> str:
        with self._lock:
            return "".join(self._log)

    def get(self, path: str, headers: dict[str, str] | None = None) -> Response:
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return Response(resp.status, _headers(resp.headers), resp.read())
        except urllib.error.HTTPError as err:
            return Response(err.code, _headers(err.headers), err.read())

    def wait_until_serving(self, path: str, headers: dict[str, str], timeout: float) -> Response:
        """The first response the app gives on `path`; fails if it exits or never answers."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise AssertionError(f"app exited with {self.process.returncode}:\n{self.log}")
            try:
                return self.get(path, headers)
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                time.sleep(0.2)
        raise AssertionError(f"app did not serve {path} within {timeout}s:\n{self.log}")

    def wait_for_exit(self, timeout: float) -> int:
        code = self.process.wait(timeout=timeout)
        return code


def _headers(msg: object) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for key, value in msg.items():  # type: ignore[attr-defined]
        out.setdefault(key.lower(), []).append(value)
    return out


def app_env(public_url: str, database_url: str, port: int, **extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    env.update(
        PUBLIC_URL=public_url,
        DATABASE_URL=database_url,
        PORT=str(port),
        SECRET_KEY="live-test-secret-key",
        TRUSTED_PROXIES="127.0.0.1/32",
        RICETTE_SPA_DIR=str(SPA_FIXTURE),
        DJANGO_SETTINGS_MODULE="ricette.settings",
        WEB_CONCURRENCY="1",
    )
    env.update(extra)
    return env


@contextmanager
def running_app(env: dict[str, str]) -> Iterator[RunningApp]:
    proc = subprocess.Popen(
        [sys.executable, str(REPO / "manage.py"), "start"],
        cwd=REPO,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    app = RunningApp(proc, int(env["PORT"]))
    threading.Thread(target=app._pump, daemon=True).start()
    try:
        yield app
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
