from allauth.account.adapter import DefaultAccountAdapter
from allauth.core.exceptions import ImmediateHttpResponse
from django.contrib.auth.base_user import AbstractBaseUser
from django.db import IntegrityError, transaction
from django.forms import Form
from django.http import HttpRequest, JsonResponse

from ricette.accounts.registration import signup_is_open


class AccountAdapter(DefaultAccountAdapter):  # type: ignore[misc]  # allauth is untyped
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        return signup_is_open()

    def save_user(
        self, request: HttpRequest, user: AbstractBaseUser, form: Form, commit: bool = True
    ) -> AbstractBaseUser:
        # The form's existence check cannot see a sign-up for the same address that commits
        # between the check and this insert; the database's uniqueness constraint can.
        try:
            with transaction.atomic():
                saved: AbstractBaseUser = super().save_user(request, user, form, commit)
                return saved
        except IntegrityError as err:
            raise ImmediateHttpResponse(
                JsonResponse(
                    {
                        "status": 400,
                        "errors": [
                            {
                                "message": "A user is already registered with this email address.",
                                "code": "email_taken",
                                "param": "email",
                            }
                        ],
                    },
                    status=400,
                )
            ) from err
