"""Every address-dependent setting is derived from PUBLIC_URL alone."""

import pytest

from ricette.public_url import (
    PublicUrlError,
    absolute_link,
    derive_settings,
    parse_public_url,
)


def test_https_root_url_derives_host_origin_and_secure_cookies() -> None:
    url = parse_public_url("https://recipes.example.org/")
    derived = derive_settings(url)

    assert (url.scheme, url.host, url.port, url.path_prefix) == ("https", "recipes.example.org", None, "/")
    assert url.origin == "https://recipes.example.org"
    assert derived.allowed_hosts == ["recipes.example.org"]
    assert derived.csrf_trusted_origins == ["https://recipes.example.org"]
    assert derived.secure_cookies is True
    assert derived.cookie_path == "/"
    assert derived.force_script_name is None
    assert derived.static_url == "/static/"


def test_https_subpath_url_puts_everything_under_the_subpath() -> None:
    url = parse_public_url("https://example.org/ricette/")
    derived = derive_settings(url)

    assert url.path_prefix == "/ricette/"
    assert url.url == "https://example.org/ricette/"
    assert derived.allowed_hosts == ["example.org"]
    assert derived.csrf_trusted_origins == ["https://example.org"]
    assert derived.secure_cookies is True
    assert derived.cookie_path == "/ricette/"
    assert derived.force_script_name == "/ricette"
    assert derived.static_url == "/ricette/static/"


def test_http_url_turns_secure_cookies_off() -> None:
    url = parse_public_url("http://ricette.lan:8080/")
    derived = derive_settings(url)

    assert (url.scheme, url.host, url.port) == ("http", "ricette.lan", 8080)
    assert url.origin == "http://ricette.lan:8080"
    assert derived.allowed_hosts == ["ricette.lan"]
    assert derived.csrf_trusted_origins == ["http://ricette.lan:8080"]
    assert derived.secure_cookies is False


def test_subpath_without_trailing_slash_is_normalised() -> None:
    assert parse_public_url("https://example.org/ricette").path_prefix == "/ricette/"


@pytest.mark.parametrize(
    "public_url, path, expected",
    [
        ("https://example.org/", "diagnostics/", "https://example.org/diagnostics/"),
        ("https://example.org/ricette/", "diagnostics/", "https://example.org/ricette/diagnostics/"),
        ("http://ricette.lan:8080/", "api/openapi.json", "http://ricette.lan:8080/api/openapi.json"),
    ],
)
def test_generated_links_come_from_public_url(public_url: str, path: str, expected: str) -> None:
    assert absolute_link(parse_public_url(public_url), path) == expected


@pytest.mark.parametrize(
    "value",
    [None, "", "example.org", "/ricette/", "ftp://example.org/", "https:///nohost", "https://example.org/?q=1"],
)
def test_public_url_that_is_not_an_absolute_http_url_is_rejected(value: str | None) -> None:
    with pytest.raises(PublicUrlError, match="PUBLIC_URL"):
        parse_public_url(value)
