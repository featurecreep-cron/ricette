"""Email delivery is optional. Without SMTP there is no verification email and no self-service
password reset, and the operator resets passwords with `manage.py changepassword`. With SMTP,
sign-up sends a verification email and self-service password reset works."""

import re
from unittest import mock

import pytest
from django.core import mail
from django.core.management import call_command

from tests.server.browser import AUTH, STRONG, Browser, is_authenticated, signed_up

pytestmark = pytest.mark.django_db

NEW_PASSWORD = "operator-issued-pass-8812"


def test_without_smtp_sign_up_needs_no_verification_email() -> None:
    browser = Browser()

    assert is_authenticated(browser.sign_up("ada@example.org"))
    assert mail.outbox == []


def test_without_smtp_self_service_password_reset_is_refused() -> None:
    signed_up("ada@example.org")

    response = Browser().post(f"{AUTH}/auth/password/request", {"email": "ada@example.org"})

    assert response.status_code in (403, 404)
    assert mail.outbox == []


def test_without_smtp_the_instance_says_self_service_reset_is_off() -> None:
    response = Browser().get("/api/instance")

    assert response.status_code == 200
    assert response.json()["email_enabled"] is False


def test_the_operator_resets_a_password_with_the_changepassword_command() -> None:
    signed_up("ada@example.org")

    with mock.patch("getpass.getpass", return_value=NEW_PASSWORD):
        call_command("changepassword", "Ada@Example.org")

    assert not is_authenticated(Browser().sign_in("ada@example.org", STRONG))
    assert is_authenticated(Browser().sign_in("ada@example.org", NEW_PASSWORD))


@pytest.mark.usefixtures("smtp_configured")
def test_with_smtp_sign_up_sends_a_verification_email_and_verifying_signs_in() -> None:
    browser = Browser()

    response = browser.sign_up("ada@example.org")

    assert response.status_code == 401
    assert [f["id"] for f in response.json()["data"]["flows"] if f.get("is_pending")] == ["verify_email"]
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["ada@example.org"]
    key = re.search(r"verify-email/([^\s/]+)", str(mail.outbox[0].body))
    assert key, mail.outbox[0].body

    assert is_authenticated(browser.post(f"{AUTH}/auth/email/verify", {"key": key.group(1)}))


@pytest.mark.usefixtures("smtp_configured")
def test_with_smtp_the_instance_says_self_service_reset_is_on() -> None:
    response = Browser().get("/api/instance")

    assert response.status_code == 200
    assert response.json()["email_enabled"] is True


@pytest.mark.usefixtures("smtp_configured")
def test_with_smtp_self_service_password_reset_works() -> None:
    browser = Browser()
    browser.sign_up("ada@example.org")
    assert len(mail.outbox) == 1
    verify = re.search(r"verify-email/([^\s/]+)", str(mail.outbox[0].body))
    assert verify
    assert is_authenticated(browser.post(f"{AUTH}/auth/email/verify", {"key": verify.group(1)}))
    mail.outbox.clear()

    response = Browser().post(f"{AUTH}/auth/password/request", {"email": "ada@example.org"})

    assert response.status_code == 200
    assert len(mail.outbox) == 1
    key = re.search(r"reset-password/([^\s/]+)", str(mail.outbox[0].body))
    assert key, mail.outbox[0].body
    reset = Browser().post(f"{AUTH}/auth/password/reset", {"key": key.group(1), "password": NEW_PASSWORD})
    assert reset.status_code in (200, 401), reset.content
    assert not is_authenticated(Browser().sign_in("ada@example.org", STRONG))
    assert is_authenticated(Browser().sign_in("ada@example.org", NEW_PASSWORD))
