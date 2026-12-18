"""Operator on/off settings read from the environment."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Flag:
    on: bool
    problem: str | None
    """Why the operator's value was not understood, when it was not."""


def parse_flag(name: str, value: str | None, when_off: str) -> Flag:
    """Only "true" turns a flag on; anything missing, empty or unrecognised leaves it off, and an
    unrecognised value is reported as a problem ending in `when_off`."""
    if value is None or not value.strip():
        return Flag(on=False, problem=None)
    word = value.strip().lower()
    if word == "true":
        return Flag(on=True, problem=None)
    if word == "false":
        return Flag(on=False, problem=None)
    return Flag(on=False, problem=f"{name}={value!r} is not true or false; {when_off}")
