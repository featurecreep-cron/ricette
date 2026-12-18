"""Start-up waits for the database, migrates before serving, and reports its address."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import psycopg

from tests.live import REPO, app_env, free_port, fresh_database, running_app

OPENAPI = "/api/openapi.json"
HOST = {"Host": "ricette.example", "X-Forwarded-Proto": "https"}


def pg_bin(name: str) -> str:
    found = shutil.which(name)
    assert found, f"{name} is not on PATH"
    return found


@contextmanager
def postgres_server(port: int) -> Iterator[None]:
    """A throwaway PostgreSQL server on 127.0.0.1:port with a trust-auth `app` database."""
    with tempfile.TemporaryDirectory() as data:
        user = os.environ.get("PGUSER", "agent")
        subprocess.run([pg_bin("initdb"), "-D", data, "-U", user, "-A", "trust"], check=True, capture_output=True)
        subprocess.run(
            [
                pg_bin("pg_ctl"), "-D", data, "-w", "-l", f"{data}/log", "start",
                "-o", f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=''",
            ],
            check=True,
            capture_output=True,
        )
        try:
            with psycopg.connect(f"postgresql://{user}@127.0.0.1:{port}/postgres", autocommit=True) as conn:
                conn.execute("CREATE DATABASE app")
            yield
        finally:
            subprocess.run([pg_bin("pg_ctl"), "-D", data, "-m", "immediate", "stop"], capture_output=True)


def test_app_retries_until_the_database_is_reachable_then_serves() -> None:
    db_port, app_port = free_port(), free_port()
    user = os.environ.get("PGUSER", "agent")
    env = app_env(
        "https://ricette.example/", f"postgresql://{user}@127.0.0.1:{db_port}/app", app_port, DB_WAIT_TIMEOUT="60"
    )
    with running_app(env) as app:
        deadline = time.monotonic() + 20
        while "waiting for the database" not in app.log:
            assert app.process.poll() is None, f"app exited before the database came up:\n{app.log}"
            assert time.monotonic() < deadline, f"app never reported waiting:\n{app.log}"
            time.sleep(0.1)
        with postgres_server(db_port):
            response = app.wait_until_serving(OPENAPI, HOST, timeout=60)
            assert response.status == 200, app.log


def test_app_exits_nonzero_naming_the_database_when_it_never_becomes_reachable() -> None:
    db_port, app_port = free_port(), free_port()
    env = app_env("https://ricette.example/", f"postgresql://agent@127.0.0.1:{db_port}/app", app_port, DB_WAIT_TIMEOUT="2")
    with running_app(env) as app:
        code = app.wait_for_exit(timeout=30)
        log = app.log

    assert code != 0
    assert f"127.0.0.1:{db_port}/app" in log
    assert "database" in log.lower()
    assert "not reachable within 2s" in log


def test_pending_migrations_are_applied_before_the_first_request_is_served() -> None:
    with fresh_database() as db_url:
        env = app_env("https://ricette.example/", db_url, free_port())
        with running_app(env) as app:
            first = app.wait_until_serving(OPENAPI, HOST, timeout=60)
            assert first.status == 200, app.log
            check = subprocess.run(
                [sys.executable, str(REPO / "manage.py"), "migrate", "--check"],
                cwd=REPO,
                env=env,
                capture_output=True,
                text=True,
            )
            log = app.log

        assert check.returncode == 0, f"schema not current after start:\n{check.stdout}{check.stderr}"
        with psycopg.connect(db_url) as conn:
            applied = conn.execute("SELECT count(*) FROM django_migrations").fetchone()
        assert applied is not None and applied[0] > 0
        assert log.index("migrations applied") < log.index("Listening at")


def test_start_up_logs_the_url_and_scheme_the_app_believes_it_has() -> None:
    with fresh_database() as db_url:
        env = app_env("https://example.org/ricette/", db_url, free_port())
        with running_app(env) as app:
            app.wait_until_serving("/ricette/api/openapi.json", {"Host": "example.org"}, timeout=60)
            log = app.log

    assert "public URL https://example.org/ricette/" in log
    assert "scheme https" in log
    assert "sub-path /ricette/" in log


def test_start_up_without_a_secret_key_generates_one_in_the_data_directory_and_serves() -> None:
    with fresh_database() as db_url, tempfile.TemporaryDirectory() as data_dir:
        env = app_env("https://ricette.example/", db_url, free_port(), RICETTE_DATA_DIR=data_dir)
        del env["SECRET_KEY"]
        with running_app(env) as app:
            response = app.wait_until_serving(OPENAPI, HOST, timeout=60)
            log = app.log
        key_file = Path(data_dir) / "secret_key"

        assert response.status == 200, log
        assert key_file.is_file(), log
        assert key_file.read_text().strip() not in log


def test_start_up_refuses_to_run_without_a_public_url() -> None:
    with fresh_database() as db_url:
        env = app_env("https://ricette.example/", db_url, free_port())
        del env["PUBLIC_URL"]
        with running_app(env) as app:
            code = app.wait_for_exit(timeout=30)
            log = app.log

    assert code != 0
    assert "PUBLIC_URL" in log


