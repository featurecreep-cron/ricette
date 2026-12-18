"""The owner resets a member's password by issuing a new temporary password. Only for members of
their own household, never for an owner; each reset is recorded without the password."""

import pytest
from django.contrib.auth import get_user_model

from ricette.households.models import MemberPasswordReset
from tests.server.browser import Browser, is_authenticated, member_of, owner_of

pytestmark = pytest.mark.django_db

CHOSEN = "member-chosen-pass-5531"
REISSUED = "reissued-temporary-4471"


def _user_id(email: str) -> int:
    return int(get_user_model().objects.get(email__iexact=email).pk)


def household() -> tuple[Browser, Browser]:
    owner = owner_of("The Lovelaces", "ada@example.org")
    member = member_of(owner, "Byron", "byron@example.org", new=CHOSEN)
    return owner, member


def test_the_owner_issues_a_member_a_new_temporary_password() -> None:
    owner, _ = household()

    response = owner.reset_member_password(_user_id("byron@example.org"), REISSUED)

    assert response.status_code == 204
    assert not is_authenticated(Browser().sign_in("byron@example.org", CHOSEN))
    again = Browser()
    assert is_authenticated(again.sign_in("byron@example.org", REISSUED))
    assert again.get("/api/me").json()["must_change_password"] is True
    assert again.get("/api/household").status_code == 403
    assert again.change_password(REISSUED, "member-new-choice-2290").status_code == 200
    assert again.get("/api/household").status_code == 200
    assert not is_authenticated(Browser().sign_in("byron@example.org", REISSUED))


def test_a_reset_is_recorded_with_who_whom_and_when_but_not_the_password() -> None:
    owner, _ = household()

    owner.reset_member_password(_user_id("byron@example.org"), REISSUED)

    record = MemberPasswordReset.objects.get()
    assert record.actor.email == "ada@example.org"
    assert record.target.email == "byron@example.org"
    assert record.created_at is not None
    for field in MemberPasswordReset._meta.concrete_fields:
        assert REISSUED not in str(getattr(record, field.attname))
    assert get_user_model().objects.get(email="byron@example.org").password.startswith("argon2$argon2id$")


def test_a_member_cannot_reset_another_members_password() -> None:
    owner, member = household()
    owner.create_member("Allegra", "allegra@example.org", "temporary-pass-9917")

    response = member.reset_member_password(_user_id("allegra@example.org"), REISSUED)

    assert response.status_code == 403
    assert not is_authenticated(Browser().sign_in("allegra@example.org", REISSUED))
    assert not MemberPasswordReset.objects.exists()


@pytest.mark.usefixtures("open_registration")
def test_the_owner_cannot_reset_anyone_outside_their_household() -> None:
    owner, _ = household()
    other_owner = owner_of("Household B", "owner-b@example.org")
    member_of(other_owner, "Member B", "member-b@example.org", new=CHOSEN)
    signed_up_only = Browser()
    signed_up_only.sign_up("loner@example.org")

    for email in ("member-b@example.org", "loner@example.org"):
        response = owner.reset_member_password(_user_id(email), REISSUED)
        assert response.status_code in (403, 404), email
        assert not is_authenticated(Browser().sign_in(email, REISSUED))
    assert not MemberPasswordReset.objects.exists()


@pytest.mark.usefixtures("open_registration")
def test_the_owner_cannot_reset_another_owners_password() -> None:
    owner, _ = household()
    owner_of("Household B", "owner-b@example.org")

    response = owner.reset_member_password(_user_id("owner-b@example.org"), REISSUED)

    assert response.status_code in (403, 404)
    assert not is_authenticated(Browser().sign_in("owner-b@example.org", REISSUED))
    assert is_authenticated(Browser().sign_in("owner-b@example.org"))
    assert not MemberPasswordReset.objects.exists()


def test_the_owner_resets_a_member_without_smtp() -> None:
    from django.core import mail

    owner, _ = household()

    assert owner.reset_member_password(_user_id("byron@example.org"), REISSUED).status_code == 204
    assert mail.outbox == []
