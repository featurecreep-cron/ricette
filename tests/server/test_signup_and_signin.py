"""Signing up, signing in and out with an email address and password; duplicate and
differently-cased addresses; how passwords are stored."""

import threading

import pytest
from django.contrib.auth import get_user_model
from django.db import connection

from tests.server.browser import STRONG, Browser, is_authenticated, signed_up

pytestmark = pytest.mark.django_db


def test_a_person_signs_up_signs_out_and_signs_back_in() -> None:
    browser = Browser()

    assert is_authenticated(browser.sign_up("ada@example.org"))
    assert browser.session().status_code == 200

    browser.sign_out()
    assert browser.session().status_code == 401

    assert is_authenticated(browser.sign_in("ada@example.org"))
    assert browser.session().status_code == 200


def test_signing_in_with_a_wrong_password_is_refused() -> None:
    signed_up("ada@example.org")
    browser = Browser()

    assert not is_authenticated(browser.sign_in("ada@example.org", "not-the-password-123"))
    assert browser.session().status_code == 401


@pytest.mark.usefixtures("open_registration")
def test_signing_up_with_an_address_that_has_an_account_is_rejected() -> None:
    signed_up("ada@example.org")

    response = Browser().sign_up("ada@example.org", "another-strong-pass-77")

    assert response.status_code == 400
    assert get_user_model().objects.count() == 1


@pytest.mark.usefixtures("open_registration")
def test_signing_up_with_a_differently_cased_address_is_rejected() -> None:
    signed_up("ada@example.org")

    response = Browser().sign_up("Ada@EXAMPLE.org", "another-strong-pass-77")

    assert response.status_code == 400
    assert get_user_model().objects.count() == 1


@pytest.mark.django_db(transaction=True)
@pytest.mark.usefixtures("open_registration")
def test_two_concurrent_sign_ups_with_one_address_create_one_account() -> None:
    signed_up("first@example.org")
    browsers = [Browser(), Browser()]
    barrier = threading.Barrier(2)
    statuses: list[int] = []

    def sign_up(browser: Browser, email: str) -> None:
        try:
            barrier.wait()
            statuses.append(browser.sign_up(email).status_code)
        finally:
            connection.close()

    threads = [
        threading.Thread(target=sign_up, args=(browsers[0], "grace@example.org")),
        threading.Thread(target=sign_up, args=(browsers[1], "Grace@example.org")),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert sorted(statuses)[0] == 200, statuses
    assert 400 <= sorted(statuses)[1] < 500, statuses
    assert get_user_model().objects.filter(email__iexact="grace@example.org").count() == 1


def test_signing_in_with_a_differently_cased_address_succeeds() -> None:
    signed_up("Ada.Lovelace@Example.org")

    assert is_authenticated(Browser().sign_in("ada.lovelace@example.ORG"))


def test_passwords_are_stored_only_as_argon2id_hashes() -> None:
    signed_up("ada@example.org", STRONG)

    stored = get_user_model().objects.get(email__iexact="ada@example.org").password

    assert stored.startswith("argon2$argon2id$"), stored
    assert STRONG not in stored
