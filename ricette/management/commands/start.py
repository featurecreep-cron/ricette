import os
import sys
from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from ricette.startup import (
    DatabaseUnreachable,
    apply_migrations,
    describe_public_url,
    describe_secret_key,
    log,
    wait_for_database,
)


class Command(BaseCommand):
    help = "Wait for the database, apply pending migrations, log the public URL, then exec gunicorn."

    requires_system_checks: list[str] = []
    requires_migrations_checks = False

    def handle(self, *args: Any, **options: Any) -> None:
        log.info(describe_public_url())
        log.info(describe_secret_key())
        for problem in (settings.RICETTE_REGISTRATION_PROBLEM, settings.RICETTE_DIAGNOSTICS_PROBLEM):
            if problem:
                log.warning("ricette: %s", problem)
        if settings.RICETTE_DIAGNOSTICS_ENABLED:
            log.info("ricette: the diagnostics page is on (DIAGNOSTICS_ENABLED=true)")
        try:
            wait_for_database(settings.RICETTE_DB_WAIT_TIMEOUT)
        except DatabaseUnreachable as err:
            raise CommandError(str(err)) from err
        apply_migrations()
        port = os.environ.get("PORT", "8000")
        workers = os.environ.get("WEB_CONCURRENCY", "2")
        sys.stdout.flush()
        sys.stderr.flush()
        # Replace this process so gunicorn is the container's single, signal-receiving process.
        os.execv(
            sys.executable,
            [
                sys.executable, "-m", "gunicorn",
                "--bind", f"0.0.0.0:{port}",
                "--workers", workers,
                "--access-logfile", "-",
                "--forwarded-allow-ips", "",
                "ricette.wsgi:application",
            ],
        )
