"""Creating a household, and the household boundary: the household a request acts on comes from
the signed-in session, never from an identifier the client sends."""

import pytest

from ricette.households.models import Household, Membership
from tests.server.browser import Browser, member_of, owner_of, signed_up

pytestmark = pytest.mark.django_db


def test_a_signed_in_person_creates_a_household_and_becomes_its_owner() -> None:
    browser = signed_up("ada@example.org")

    response = browser.create_household("The Lovelaces")

    assert response.status_code == 201
    assert response.json()["name"] == "The Lovelaces"
    assert response.json()["role"] == "owner"
    membership = Membership.objects.get(user__email__iexact="ada@example.org")
    assert membership.role == "owner"
    assert membership.household.name == "The Lovelaces"
    current = browser.get("/api/household")
    assert current.status_code == 200
    assert current.json() == response.json()


def test_creating_a_household_needs_a_signed_in_person() -> None:
    response = Browser().create_household("Nobody's")

    assert response.status_code in (401, 403)
    assert not Household.objects.exists()


def two_households() -> tuple[Browser, Household, Browser, Household]:
    """A member of household A, and the owner of household B with one member of its own."""
    owner_a = owner_of("Household A", "owner-a@example.org")
    member_a = member_of(owner_a, "Member A", "member-a@example.org")
    owner_b = owner_of("Household B", "owner-b@example.org")
    member_of(owner_b, "Member B", "member-b@example.org")
    return (
        member_a,
        Household.objects.get(name="Household A"),
        owner_b,
        Household.objects.get(name="Household B"),
    )


@pytest.mark.usefixtures("open_registration")
def test_household_requests_naming_another_households_id_get_their_own_household_or_nothing() -> None:
    member_a, household_a, _, household_b = two_households()
    b_member = Membership.objects.get(household=household_b, role="member").user

    current = member_a.get("/api/household", household=household_b.pk, household_id=household_b.pk)
    members = member_a.get("/api/household/members", household=household_b.pk, household_id=household_b.pk)
    by_id = member_a.get(f"/api/households/{household_b.pk}")
    b_members_by_id = member_a.get(f"/api/households/{household_b.pk}/members")
    b_member_by_id = member_a.get(f"/api/household/members/{b_member.pk}")

    assert current.status_code == 200
    assert current.json()["id"] == household_a.pk
    assert current.json()["name"] == "Household A"
    assert members.status_code == 200
    assert {m["email"] for m in members.json()} == {"owner-a@example.org", "member-a@example.org"}
    for response in (by_id, b_members_by_id, b_member_by_id):
        assert response.status_code in (403, 404)
        assert b"Household B" not in response.content
        assert b"member-b@example.org" not in response.content
        assert b"owner-b@example.org" not in response.content


@pytest.mark.usefixtures("open_registration")
def test_no_household_data_leaks_into_another_households_responses() -> None:
    member_a, _, owner_b, _ = two_households()

    for path in ("/api/household", "/api/household/members", "/api/me"):
        body = member_a.get(path).content
        assert b"Household B" not in body
        assert b"member-b@example.org" not in body
        assert b"owner-b@example.org" not in body
        assert owner_b.get(path).status_code == 200
