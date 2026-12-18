"""A member signing in with a temporary password must set a new one before any other request
succeeds; the temporary password then stops working. Temporary passwords are stored as hashes."""

import pytest
from django.contrib.auth import get_user_model

from tests.server.browser import Browser, is_authenticated, owner_of

pytestmark = pytest.mark.django_db

TEMPORARY = "temporary-pass-9917"
CHOSEN = "member-chosen-pass-5531"


def temporary_member() -> Browser:
    """A member the owner just created, signed in with the temporary password."""
    owner = owner_of("The Lovelaces", "ada@example.org")
    assert owner.create_member("Byron", "byron@example.org", TEMPORARY).status_code == 201
    browser = Browser()
    assert is_authenticated(browser.sign_in("byron@example.org", TEMPORARY))
    return browser


def test_a_member_with_a_temporary_password_must_change_it_before_any_other_request() -> None:
    member = temporary_member()
    me = member.get("/api/me")
    assert me.status_code == 200
    assert me.json()["must_change_password"] is True

    assert member.get("/api/household").status_code == 403
    assert member.get("/api/household/members").status_code == 403
    assert member.create_household("Another").status_code == 403
    assert member.create_member("X", "x@example.org", TEMPORARY).status_code == 403
    assert member.get("/api/auth/browser/v1/account/email").status_code == 403


def test_after_changing_the_temporary_password_requests_succeed() -> None:
    member = temporary_member()
    assert member.change_password(TEMPORARY, CHOSEN).status_code == 200

    assert member.get("/api/me").json()["must_change_password"] is False
    household = member.get("/api/household")
    assert household.status_code == 200
    assert household.json()["name"] == "The Lovelaces"


def test_the_temporary_password_stops_working_once_changed() -> None:
    member = temporary_member()
    assert member.change_password(TEMPORARY, CHOSEN).status_code == 200

    assert not is_authenticated(Browser().sign_in("byron@example.org", TEMPORARY))
    assert is_authenticated(Browser().sign_in("byron@example.org", CHOSEN))


def test_signing_in_again_with_the_temporary_password_still_requires_the_change() -> None:
    temporary_member()
    again = Browser()
    assert is_authenticated(again.sign_in("byron@example.org", TEMPORARY))

    assert again.get("/api/household").status_code == 403


def test_temporary_passwords_are_stored_only_as_argon2id_hashes() -> None:
    temporary_member()
    stored = get_user_model().objects.get(email__iexact="byron@example.org").password

    assert stored.startswith("argon2$argon2id$"), stored
    assert TEMPORARY not in stored
