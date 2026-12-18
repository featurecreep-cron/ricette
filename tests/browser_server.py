"""Serve the app on a fresh database for the browser app's system tests.

Usage: python -m tests.browser_server NAME...   Starts one app per NAME, each on its own empty
database, prints one line "READY NAME URL" per app, and serves until stdin closes.
"""

import sys
from contextlib import ExitStack

from tests.live import app_env, free_port, fresh_database, running_app


def main(names: list[str]) -> None:
    with ExitStack() as stack:
        for name in names:
            port = free_port()
            url = f"http://127.0.0.1:{port}/"
            db_url = stack.enter_context(fresh_database())
            env = app_env(url, db_url, port)
            env.pop("REGISTRATION_OPEN", None)
            app = stack.enter_context(running_app(env))
            app.wait_until_serving("/api/openapi.json", {}, timeout=60)
            print(f"READY {name} {url}", flush=True)
        sys.stdin.read()


if __name__ == "__main__":
    main(sys.argv[1:])
