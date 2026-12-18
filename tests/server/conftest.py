from collections.abc import Iterator

import pytest
from django.core.cache import cache
from pytest_django.fixtures import Settings


@pytest.fixture(autouse=True)
def _fresh_rate_limits() -> Iterator[None]:
    # allauth's rate limits live in the cache; each test starts with none spent.
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def open_registration(settings: Settings) -> None:
    settings.RICETTE_REGISTRATION_OPEN = True


@pytest.fixture
def smtp_configured(settings: Settings) -> None:
    """The settings an install derives when the operator configures SMTP; mail goes to the test outbox."""
    from ricette.mail import email_settings

    for name, value in email_settings({"SMTP_HOST": "smtp.example", "EMAIL_FROM": "ricette@example.org"}).items():
        setattr(settings, name, value)
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
