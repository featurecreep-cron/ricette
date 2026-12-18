import json
from pathlib import Path
from typing import Any

from django.core.management.base import BaseCommand, CommandParser

from ricette.api import api


class Command(BaseCommand):
    help = "Write the API's OpenAPI definition, with paths relative to the app root (independent of PUBLIC_URL)."

    requires_system_checks: list[str] = []

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("output", type=Path)

    def handle(self, *args: Any, **options: Any) -> None:
        schema = api.get_openapi_schema(path_prefix="/api")
        output: Path = options["output"]
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n")
