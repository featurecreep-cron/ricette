"""Email delivery is optional: the settings that follow from whether SMTP is configured.

SMTP_HOST       turns email on; without it ricette sends no email at all
SMTP_PORT       default 587
SMTP_USERNAME   and SMTP_PASSWORD, when the server needs them
SMTP_SECURITY   starttls (default), tls (implicit TLS, usually port 465) or none
EMAIL_FROM      the sender address (default ricette@SMTP_HOST)

With SMTP, sign-up and sign-in need a verified address and self-service password reset is on.
Without it there is no verification and no self-service reset: the operator resets passwords
with `manage.py changepassword`.
"""

from collections.abc import Mapping

from django.core.exceptions import ImproperlyConfigured

_SECURITY = {"starttls": (True, False), "tls": (False, True), "none": (False, False)}


def email_settings(environ: Mapping[str, str]) -> dict[str, object]:
    """The Django and allauth settings for the SMTP configuration in `environ`."""
    host = environ.get("SMTP_HOST", "").strip()
    if not host:
        return {
            "RICETTE_EMAIL_ENABLED": False,
            "ACCOUNT_EMAIL_VERIFICATION": "none",
            "EMAIL_BACKEND": "django.core.mail.backends.dummy.EmailBackend",
        }
    security = environ.get("SMTP_SECURITY", "starttls").strip().lower()
    if security not in _SECURITY:
        raise ImproperlyConfigured(f"SMTP_SECURITY must be starttls, tls or none, not {security!r}")
    port = environ.get("SMTP_PORT", "587").strip()
    if not port.isdigit():
        raise ImproperlyConfigured(f"SMTP_PORT must be a port number, not {port!r}")
    use_tls, use_ssl = _SECURITY[security]
    sender = environ.get("EMAIL_FROM", "").strip() or f"ricette@{host}"
    return {
        "RICETTE_EMAIL_ENABLED": True,
        "ACCOUNT_EMAIL_VERIFICATION": "mandatory",
        "EMAIL_BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "EMAIL_HOST": host,
        "EMAIL_PORT": int(port),
        "EMAIL_HOST_USER": environ.get("SMTP_USERNAME", ""),
        "EMAIL_HOST_PASSWORD": environ.get("SMTP_PASSWORD", ""),
        "EMAIL_USE_TLS": use_tls,
        "EMAIL_USE_SSL": use_ssl,
        "DEFAULT_FROM_EMAIL": sender,
        "SERVER_EMAIL": sender,
    }
