from typing import Any, ClassVar

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

# Email addresses compare case-insensitively everywhere the database compares them: in
# lookups, in the uniqueness check that keeps two concurrent sign-ups from both succeeding,
# and in Django's own commands such as `changepassword`.
CASE_INSENSITIVE = "case_insensitive"


class UserManager(BaseUserManager["User"]):
    def create_user(self, email: str, password: str | None = None, **extra: Any) -> "User":
        user = self.model(email=normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user


def normalize_email(email: str) -> str:
    """The stored form of an address: trimmed and lower-cased, as allauth stores it."""
    return email.strip().lower()


class User(AbstractBaseUser):
    """A person's account. The email address is the sign-in identifier."""

    email = models.EmailField(max_length=254, unique=True, db_collation=CASE_INSENSITIVE)
    name = models.CharField(max_length=150, blank=True)
    must_change_password = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS: ClassVar[list[str]] = []

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="accounts_user_email_lower_unique")]

    def __str__(self) -> str:
        return self.email
