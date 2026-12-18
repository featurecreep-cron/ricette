from django.conf import settings
from django.http import HttpRequest
from ninja import NinjaAPI, Schema

from ricette.accounts.registration import signup_is_open
from ricette.households.api import router as households_router

api = NinjaAPI(title="ricette", version="0", urls_namespace="api")


class Health(Schema):
    status: str


@api.get("/health", response=Health, operation_id="health")
def health(request: HttpRequest) -> Health:
    return Health(status="ok")


class Instance(Schema):
    signup_open: bool
    """Whether a visitor may create an account now."""
    email_enabled: bool
    """Whether SMTP is configured: email verification and self-service password reset are on."""


@api.get("/instance", response=Instance, operation_id="instance")
def instance(request: HttpRequest) -> Instance:
    return Instance(signup_open=signup_is_open(), email_enabled=settings.RICETTE_EMAIL_ENABLED)


api.add_router("/", households_router)
