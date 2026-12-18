from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "ricette.accounts"
    label = "accounts"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from ricette.accounts import signals  # noqa: F401  (connects the receivers)
