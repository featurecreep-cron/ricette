from collections.abc import Callable
from typing import Any

from django.conf import settings
from django.http import HttpRequest, HttpResponse, JsonResponse

# allauth's headless views for self-service password reset, by URL name.
_SELF_SERVICE_RESET = {"request_password_reset", "reset_password"}


class SelfServiceResetNeedsEmailMiddleware:
    """Without SMTP there is no self-service password reset: its endpoints answer 404."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_view(
        self, request: HttpRequest, view: Callable[..., Any], args: Any, kwargs: Any
    ) -> HttpResponse | None:
        match = request.resolver_match
        if (
            not settings.RICETTE_EMAIL_ENABLED
            and match is not None
            and "headless" in match.namespaces
            and match.url_name in _SELF_SERVICE_RESET
        ):
            return JsonResponse({"status": 404, "errors": [{"message": "Password reset is not available."}]},
                                status=404)
        return None


# What a person who must replace a temporary password may still reach: who they are, the
# instance's settings, their session (to read it or sign out) and the password change itself.
_ALLOWED_BEFORE_PASSWORD_CHANGE = {
    "headless:browser:account:current_session",
    "headless:browser:account:change_password",
    "headless:browser:config",
    "api:me",
    "api:instance",
}


class PasswordChangeRequiredMiddleware:
    """A person signed in with a temporary password gets 403 on every other request until
    they have set a password of their own."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_view(
        self, request: HttpRequest, view: Callable[..., Any], args: Any, kwargs: Any
    ) -> HttpResponse | None:
        user = request.user
        if not (user.is_authenticated and getattr(user, "must_change_password", False)):
            return None
        match = request.resolver_match
        if match is not None and match.view_name in _ALLOWED_BEFORE_PASSWORD_CHANGE:
            return None
        return JsonResponse(
            {"detail": "Set a new password before continuing.", "code": "password_change_required"}, status=403
        )
