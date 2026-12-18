"""The household boundary: every household-scoped request acts on the signed-in person's own
household, found from their session's user and never from an identifier the client sends."""

from django.http import HttpRequest
from ninja.errors import HttpError

from ricette.households.models import Membership


def current_membership(request: HttpRequest) -> Membership | None:
    user = request.user
    if not user.is_authenticated:
        return None
    return Membership.objects.select_related("household").filter(user_id=user.pk).first()


def require_membership(request: HttpRequest) -> Membership:
    membership = current_membership(request)
    if membership is None:
        raise HttpError(404, "You do not belong to a household.")
    return membership


def require_owner(request: HttpRequest) -> Membership:
    membership = require_membership(request)
    if membership.role != Membership.Role.OWNER:
        raise HttpError(403, "Only the household's owner can do this.")
    return membership
