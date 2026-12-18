from typing import Any

from allauth.account.signals import password_changed, password_reset
from django.dispatch import receiver

from ricette.accounts.models import User


@receiver(password_changed)
@receiver(password_reset)
def temporary_password_replaced(sender: Any, user: User, **kwargs: Any) -> None:
    """Setting one's own password ends the requirement to replace a temporary one."""
    if user.must_change_password:
        user.must_change_password = False
        user.save(update_fields=["must_change_password"])
