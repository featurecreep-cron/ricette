"""The owner creates member accounts with a name, an email and a temporary password; the member
belongs to the owner's household at once. Only the owner adds members, only to their own household."""

import pytest
from django.contrib.auth import get_user_model

from ricette.households.models import Household, Membership
from tests.server.browser import Browser, is_authenticated, member_of, owner_of, signed_up

pytestmark = pytest.mark.django_db

TEMPORARY = "temporary-pass-9917"


def test_the_owner_creates_a_member_who_belongs_to_the_household_at_once() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")

    response = owner.create_member("Byron", "byron@example.org", TEMPORARY)

    assert response.status_code == 201
    assert response.json()["name"] == "Byron"
    assert response.json()["email"] == "byron@example.org"
    assert response.json()["role"] == "member"
    membership = Membership.objects.get(user__email__iexact="byron@example.org")
    assert membership.household.name == "The Lovelaces"
    assert membership.role == "member"
    listed = owner.get("/api/household/members").json()
    assert {(m["name"], m["email"], m["role"]) for m in listed} >= {("Byron", "byron@example.org", "member")}


def test_a_new_member_sees_the_owners_household_when_they_sign_in() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")

    member = member_of(owner, "Byron", "byron@example.org")

    household = member.get("/api/household")
    assert household.status_code == 200
    assert household.json()["name"] == "The Lovelaces"
    assert household.json()["role"] == "member"
    me = member.get("/api/me").json()
    assert me["name"] == "Byron"
    assert me["household"]["name"] == "The Lovelaces"


def test_creating_a_member_works_while_registration_is_closed_and_without_smtp() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")
    assert Browser().sign_up("stranger@example.org").status_code == 403

    response = owner.create_member("Byron", "byron@example.org", TEMPORARY)

    assert response.status_code == 201
    assert is_authenticated(Browser().sign_in("byron@example.org", TEMPORARY))


def test_a_member_who_is_not_the_owner_cannot_create_member_accounts() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")
    member = member_of(owner, "Byron", "byron@example.org")

    response = member.create_member("Ada junior", "junior@example.org", TEMPORARY)

    assert response.status_code == 403
    assert not get_user_model().objects.filter(email__iexact="junior@example.org").exists()


@pytest.mark.usefixtures("open_registration")
def test_a_person_without_a_household_cannot_create_member_accounts() -> None:
    owner_of("The Lovelaces", "ada@example.org")
    loner = signed_up("loner@example.org")

    signed_in = loner.create_member("Ghost", "ghost@example.org", TEMPORARY)
    anonymous = Browser().create_member("Ghost", "ghost@example.org", TEMPORARY)

    assert signed_in.status_code in (403, 404)
    assert anonymous.status_code in (401, 403)
    assert not get_user_model().objects.filter(email__iexact="ghost@example.org").exists()


@pytest.mark.usefixtures("open_registration")
def test_nobody_can_create_a_member_in_another_household() -> None:
    owner_a = owner_of("Household A", "owner-a@example.org")
    owner_of("Household B", "owner-b@example.org")
    household_b = Household.objects.get(name="Household B")

    response = owner_a.create_member(
        "Intruder", "intruder@example.org", TEMPORARY, household=household_b.pk, household_id=household_b.pk
    )
    by_id = owner_a.post(
        f"/api/households/{household_b.pk}/members",
        {"name": "Intruder 2", "email": "intruder2@example.org", "temporary_password": TEMPORARY},
    )

    assert Membership.objects.filter(household=household_b).count() == 1
    assert by_id.status_code in (403, 404)
    assert not get_user_model().objects.filter(email__iexact="intruder2@example.org").exists()
    if response.status_code == 201:
        assert Membership.objects.get(user__email__iexact="intruder@example.org").household.name == "Household A"
    else:
        assert response.status_code in (400, 422)


def test_creating_a_member_with_an_address_that_has_an_account_is_rejected() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")
    owner.create_member("Byron", "byron@example.org", TEMPORARY)

    response = owner.create_member("Byron again", "byron@example.org", TEMPORARY)

    assert response.status_code == 409
    assert get_user_model().objects.filter(email__iexact="byron@example.org").count() == 1


def test_creating_a_member_with_a_differently_cased_existing_address_is_rejected() -> None:
    owner = owner_of("The Lovelaces", "ada@example.org")

    response = owner.create_member("Ada twin", "ADA@Example.ORG", TEMPORARY)

    assert response.status_code == 409
    assert get_user_model().objects.filter(email__iexact="ada@example.org").count() == 1
