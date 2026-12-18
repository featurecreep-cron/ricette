"""Who may sign up: the first account on an install, and after that only while the operator
has opened registration (REGISTRATION_OPEN=true)."""

from dataclasses import dataclass

from django.conf import settings
from django.contrib.auth import get_user_model

from ricette.flags import parse_flag


@dataclass(frozen=True)
class RegistrationSetting:
    open: bool
    problem: str | None
    """Why the operator's value was not understood, when it was not."""


def parse_registration_open(value: str | None) -> RegistrationSetting:
    """Only "true" opens registration; anything missing, empty or unrecognised keeps it closed."""
    flag = parse_flag("REGISTRATION_OPEN", value, "registration stays closed")
    return RegistrationSetting(open=flag.on, problem=flag.problem)


def signup_is_open() -> bool:
    return bool(settings.RICETTE_REGISTRATION_OPEN) or not get_user_model().objects.exists()
