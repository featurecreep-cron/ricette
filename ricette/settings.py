"""Django settings. Operator configuration comes from the environment only.

PUBLIC_URL         the address users reach ricette at, e.g. https://example.org/ricette/
TRUSTED_PROXIES    comma-separated addresses or CIDR ranges whose forwarded headers are believed
SECRET_KEY         Django's signing key; optional: without it a key is generated once into
                   RICETTE_DATA_DIR/secret_key and reused on every later start
RICETTE_DATA_DIR   the app's own data directory (default ./data; /app/data in the image)
DIAGNOSTICS_ENABLED "true" turns the diagnostics page on; anything else keeps it unreachable
DATABASE_URL       postgresql://user:password@host:port/name
DB_WAIT_TIMEOUT    seconds to keep retrying the database at start-up (default 60)
RICETTE_SPA_DIR    the built browser app (default frontend/dist)
REGISTRATION_OPEN  "true" lets anyone sign up once the first account exists; anything else keeps
                   registration closed
SMTP_*, EMAIL_FROM optional email delivery; see ricette/mail.py
"""

import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured

from ricette.accounts.registration import parse_registration_open
from ricette.flags import parse_flag
from ricette.mail import email_settings
from ricette.proxy import parse_trusted_proxies
from ricette.public_url import derive_settings, parse_public_url
from ricette.secret_key import load_or_create_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

PUBLIC_URL = parse_public_url(os.environ.get("PUBLIC_URL"))
_derived = derive_settings(PUBLIC_URL)

RICETTE_DATA_DIR = Path(os.environ.get("RICETTE_DATA_DIR") or BASE_DIR / "data")
try:
    _secret_key = load_or_create_secret_key(RICETTE_DATA_DIR, os.environ.get("SECRET_KEY"))
except (OSError, ValueError) as err:
    raise ImproperlyConfigured(
        f"no SECRET_KEY is set and none could be kept in {RICETTE_DATA_DIR}: {err}. "
        "Make RICETTE_DATA_DIR a writable, persistent directory, or set SECRET_KEY."
    ) from err
SECRET_KEY = _secret_key.value
RICETTE_SECRET_KEY_FILE = _secret_key.path
RICETTE_SECRET_KEY_GENERATED = _secret_key.generated
DEBUG = False

ALLOWED_HOSTS = _derived.allowed_hosts
CSRF_TRUSTED_ORIGINS = _derived.csrf_trusted_origins
SESSION_COOKIE_SECURE = _derived.secure_cookies
CSRF_COOKIE_SECURE = _derived.secure_cookies
SESSION_COOKIE_PATH = _derived.cookie_path
CSRF_COOKIE_PATH = _derived.cookie_path
FORCE_SCRIPT_NAME = _derived.force_script_name
STATIC_URL = _derived.static_url
USE_X_FORWARDED_HOST = False
USE_X_FORWARDED_PORT = False

RICETTE_TRUSTED_PROXIES = parse_trusted_proxies(os.environ.get("TRUSTED_PROXIES"))
RICETTE_DB_WAIT_TIMEOUT = float(os.environ.get("DB_WAIT_TIMEOUT", "60"))
RICETTE_SPA_DIR = Path(os.environ.get("RICETTE_SPA_DIR", BASE_DIR / "frontend" / "dist"))

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "ricette",
    "ricette.accounts",
    "ricette.households",
    "allauth",
    "allauth.account",
    "allauth.headless",
]

AUTH_USER_MODEL = "accounts.User"

MIDDLEWARE = [
    "ricette.proxy.TrustedProxyMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "allauth.account.middleware.AccountMiddleware",
    "ricette.accounts.middleware.SelfServiceResetNeedsEmailMiddleware",
    "ricette.accounts.middleware.PasswordChangeRequiredMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "ricette.urls"
WSGI_APPLICATION = "ricette.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
    }
]


def _database_from_url(url: str) -> dict[str, object]:
    parts = urlsplit(url)
    if parts.scheme not in ("postgres", "postgresql"):
        raise ImproperlyConfigured("DATABASE_URL must be a postgresql:// URL")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": unquote(parts.path.lstrip("/")),
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": parts.hostname or "",
        "PORT": str(parts.port or ""),
        "OPTIONS": {"connect_timeout": 3},
    }


DATABASES = {"default": _database_from_url(os.environ.get("DATABASE_URL", "postgresql:///ricette"))}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

STATIC_ROOT = BASE_DIR / "build" / "static"
WHITENOISE_ROOT = RICETTE_SPA_DIR

USE_TZ = True
TIME_ZONE = "UTC"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"stderr": {"class": "logging.StreamHandler"}},
    "loggers": {"ricette": {"handlers": ["stderr"], "level": "INFO"}},
}

# Accounts: django-allauth in headless browser mode, email and password only.
AUTHENTICATION_BACKENDS = ["allauth.account.auth_backends.AuthenticationBackend"]
# Passwords are stored only as Argon2id hashes.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
ACCOUNT_ADAPTER = "ricette.accounts.adapter.AccountAdapter"
ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*"]
ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_UNIQUE_EMAIL = True
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
# Stored random confirmation keys: they are URL-safe, so the emailed link carries them unchanged.
ACCOUNT_EMAIL_CONFIRMATION_HMAC = False
HEADLESS_ONLY = True
HEADLESS_CLIENTS = ("browser",)
# Links in emails lead to the browser app's own screens.
HEADLESS_FRONTEND_URLS = {
    "account_confirm_email": PUBLIC_URL.url + "verify-email/{key}",
    "account_reset_password": PUBLIC_URL.url + "forgot-password",
    "account_reset_password_from_key": PUBLIC_URL.url + "reset-password/{key}",
    "account_signup": PUBLIC_URL.url + "sign-up",
}

_registration = parse_registration_open(os.environ.get("REGISTRATION_OPEN"))
RICETTE_REGISTRATION_OPEN = _registration.open
RICETTE_REGISTRATION_PROBLEM = _registration.problem

_diagnostics = parse_flag("DIAGNOSTICS_ENABLED", os.environ.get("DIAGNOSTICS_ENABLED"), "the diagnostics page stays off")
RICETTE_DIAGNOSTICS_ENABLED = _diagnostics.on
RICETTE_DIAGNOSTICS_PROBLEM = _diagnostics.problem

_email = email_settings(os.environ)
RICETTE_EMAIL_ENABLED = bool(_email["RICETTE_EMAIL_ENABLED"])
globals().update({k: v for k, v in _email.items() if k != "RICETTE_EMAIL_ENABLED"})
