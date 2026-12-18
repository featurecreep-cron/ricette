from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import HttpRequest
from ninja import Router, Schema
from ninja.errors import HttpError
from ninja.security import django_auth

from ricette.accounts.models import User, normalize_email
from ricette.households.models import Household, MemberPasswordReset, Membership
from ricette.households.scope import current_membership, require_membership, require_owner

router = Router(auth=django_auth, tags=["households"])


class HouseholdIn(Schema):
    name: str


class HouseholdOut(Schema):
    id: int
    name: str
    role: str
    """The signed-in person's role in it: "owner" or "member"."""


class MemberIn(Schema):
    name: str
    email: str
    temporary_password: str


class MemberOut(Schema):
    id: int
    name: str
    email: str
    role: str


class TemporaryPasswordIn(Schema):
    temporary_password: str


class Me(Schema):
    email: str
    name: str
    must_change_password: bool
    household: HouseholdOut | None


def _household_out(membership: Membership) -> HouseholdOut:
    return HouseholdOut(id=membership.household.pk, name=membership.household.name, role=membership.role)


def _member_out(membership: Membership) -> MemberOut:
    user = membership.user
    return MemberOut(id=user.pk, name=user.name, email=user.email, role=membership.role)


def _check_temporary_password(password: str, user: User) -> None:
    try:
        validate_password(password, user)
    except ValidationError as err:
        raise HttpError(400, " ".join(err.messages)) from err


def _signed_in(request: HttpRequest) -> User:
    # django_auth has already refused anonymous requests.
    user = request.user
    assert isinstance(user, User)
    return user


@router.get("/me", response=Me, operation_id="me")
def me(request: HttpRequest) -> Me:
    user = _signed_in(request)
    membership = current_membership(request)
    return Me(
        email=user.email,
        name=user.name,
        must_change_password=user.must_change_password,
        household=_household_out(membership) if membership else None,
    )


@router.post("/household", response={201: HouseholdOut}, operation_id="create_household")
def create_household(request: HttpRequest, body: HouseholdIn) -> tuple[int, HouseholdOut]:
    name = body.name.strip()
    if not name:
        raise HttpError(400, "A household needs a name.")
    try:
        with transaction.atomic():
            household = Household.objects.create(name=name)
            membership = Membership.objects.create(
                user=_signed_in(request), household=household, role=Membership.Role.OWNER
            )
    except IntegrityError as err:
        raise HttpError(409, "You already belong to a household.") from err
    return 201, _household_out(membership)


@router.get("/household", response=HouseholdOut, operation_id="household")
def household(request: HttpRequest) -> HouseholdOut:
    return _household_out(require_membership(request))


@router.get("/household/members", response=list[MemberOut], operation_id="household_members")
def household_members(request: HttpRequest) -> list[MemberOut]:
    membership = require_membership(request)
    memberships = membership.household.memberships.select_related("user").order_by("role", "user__name", "user__email")
    return [_member_out(m) for m in memberships]


@router.post("/household/members", response={201: MemberOut}, operation_id="create_member")
def create_member(request: HttpRequest, body: MemberIn) -> tuple[int, MemberOut]:
    owner = require_owner(request)
    name = body.name.strip()
    email = normalize_email(body.email)
    if not name:
        raise HttpError(400, "A member needs a name.")
    try:
        validate_email(email)
    except ValidationError as err:
        raise HttpError(400, "Enter a valid email address.") from err
    taken = HttpError(409, "An account with this email address already exists.")
    if get_user_model().objects.filter(email=email).exists() or EmailAddress.objects.filter(email__iexact=email).exists():
        raise taken
    user = User(email=email, name=name, must_change_password=True)
    _check_temporary_password(body.temporary_password, user)
    user.set_password(body.temporary_password)
    try:
        with transaction.atomic():
            user.save()
            EmailAddress.objects.create(user=user, email=email, primary=True, verified=False)
            membership = Membership.objects.create(user=user, household=owner.household, role=Membership.Role.MEMBER)
    except IntegrityError as err:
        raise taken from err
    return 201, _member_out(membership)


@router.post("/household/members/{member_id}/temporary-password", response={204: None},
             operation_id="reissue_temporary_password")
def reissue_temporary_password(request: HttpRequest, member_id: int, body: TemporaryPasswordIn) -> tuple[int, None]:
    owner = require_owner(request)
    target = (
        Membership.objects.select_related("user")
        .filter(household=owner.household, user_id=member_id)
        .first()
    )
    if target is None:
        raise HttpError(404, "There is no such member in your household.")
    if target.role != Membership.Role.MEMBER:
        raise HttpError(403, "An owner's password cannot be reset this way.")
    user = target.user
    _check_temporary_password(body.temporary_password, user)
    with transaction.atomic():
        user.set_password(body.temporary_password)
        user.must_change_password = True
        user.save(update_fields=["password", "must_change_password"])
        MemberPasswordReset.objects.create(household=owner.household, actor=_signed_in(request), target=user)
    return 204, None
