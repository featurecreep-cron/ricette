"""Start-up: wait for the database, apply migrations, report the address, then serve."""

import logging
import time

from django.conf import settings
from django.core.management import call_command
from django.db import OperationalError, connections

from ricette.public_url import PublicUrl

log = logging.getLogger("ricette.startup")


class DatabaseUnreachable(Exception):
    """The database did not accept a connection within the configured timeout."""


def database_label() -> str:
    """The configured database as host:port/name, for operator-facing messages."""
    db = settings.DATABASES["default"]
    return f"{db.get('HOST') or 'localhost'}:{db.get('PORT') or 5432}/{db.get('NAME')}"


def wait_for_database(timeout: float, interval: float = 1.0) -> None:
    """Return once the database accepts a connection; raise DatabaseUnreachable after `timeout` seconds."""
    connection = connections["default"]
    deadline = time.monotonic() + timeout
    attempt = 0
    while True:
        attempt += 1
        try:
            connection.ensure_connection()
            if attempt > 1:
                log.info("ricette: database %s is reachable", database_label())
            return
        except OperationalError as err:
            connection.close()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                reason = str(err).strip().splitlines()[0] if str(err).strip() else type(err).__name__
                raise DatabaseUnreachable(
                    f"ricette: database {database_label()} not reachable within {timeout:g}s: {reason}"
                ) from err
            log.info("ricette: waiting for the database %s (attempt %d)", database_label(), attempt)
            time.sleep(min(interval, remaining))


def apply_migrations() -> None:
    call_command("migrate", interactive=False, verbosity=0)
    log.info("ricette: migrations applied")


def describe_public_url() -> str:
    """The start-up line stating the URL and scheme the app believes it has."""
    public_url: PublicUrl = settings.PUBLIC_URL
    return (
        f"ricette: public URL {public_url.url} (scheme {public_url.scheme}, "
        f"host {public_url.host}, sub-path {public_url.path_prefix})"
    )


def describe_secret_key() -> str:
    """Where the signing key came from; never the key itself."""
    key_file = settings.RICETTE_SECRET_KEY_FILE
    if key_file is None:
        return "ricette: secret key from SECRET_KEY"
    action = "generated into" if settings.RICETTE_SECRET_KEY_GENERATED else "read from"
    return f"ricette: secret key {action} {key_file}"
