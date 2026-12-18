"""The secret key: generated once into the app's data directory when the operator supplies none,
reused on every later start, and overridden by a supplied SECRET_KEY."""

import os
import stat
import subprocess
import sys
from pathlib import Path

from ricette.secret_key import KEY_FILE_NAME, load_or_create_secret_key
from tests.live import REPO

PRINT_KEY = "from django.conf import settings; print(settings.SECRET_KEY)"


def test_first_load_without_a_supplied_key_creates_a_private_key_file(tmp_path: Path) -> None:
    key = load_or_create_secret_key(tmp_path, None)

    key_file = tmp_path / KEY_FILE_NAME
    assert key_file.is_file()
    assert key.value == key_file.read_text().strip()
    assert len(key.value) >= 50
    assert key.path == key_file
    assert key.generated
    assert stat.S_IMODE(key_file.stat().st_mode) == 0o600


def test_a_later_load_reuses_the_key_file(tmp_path: Path) -> None:
    first = load_or_create_secret_key(tmp_path, None)
    second = load_or_create_secret_key(tmp_path, "")

    assert first.value
    assert second.value == first.value
    assert not second.generated


def test_a_supplied_key_takes_precedence_and_writes_no_file(tmp_path: Path) -> None:
    key = load_or_create_secret_key(tmp_path, "operator-supplied-key")

    assert key.value == "operator-supplied-key"
    assert key.path is None
    assert not (tmp_path / KEY_FILE_NAME).exists()


def test_a_supplied_key_takes_precedence_over_an_existing_key_file(tmp_path: Path) -> None:
    generated = load_or_create_secret_key(tmp_path, None)

    key = load_or_create_secret_key(tmp_path, "operator-supplied-key")

    assert generated.value
    assert key.value == "operator-supplied-key"
    assert (tmp_path / KEY_FILE_NAME).read_text().strip() == generated.value


def _settings_secret_key(data_dir: Path, **env: str) -> str:
    """SECRET_KEY as the real settings module computes it in a fresh process."""
    child = {k: v for k, v in os.environ.items() if k not in ("SECRET_KEY",) and not k.startswith("DJANGO_")}
    child.update(
        PUBLIC_URL="https://ricette.example/",
        RICETTE_DATA_DIR=str(data_dir),
        DJANGO_SETTINGS_MODULE="ricette.settings",
        **env,
    )
    result = subprocess.run(
        [sys.executable, "-c", f"import django; django.setup(); {PRINT_KEY}"],
        cwd=REPO, env=child, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def test_settings_generate_the_key_on_first_start_and_reuse_it_on_the_next(tmp_path: Path) -> None:
    first = _settings_secret_key(tmp_path)
    second = _settings_secret_key(tmp_path)

    assert first
    assert (tmp_path / KEY_FILE_NAME).read_text().strip() == first
    assert second == first


def test_settings_prefer_a_supplied_secret_key(tmp_path: Path) -> None:
    generated = _settings_secret_key(tmp_path)

    supplied = _settings_secret_key(tmp_path, SECRET_KEY="operator-supplied-key")

    assert generated
    assert supplied == "operator-supplied-key"


def test_an_empty_secret_key_counts_as_not_supplied(tmp_path: Path) -> None:
    key = _settings_secret_key(tmp_path, SECRET_KEY="")

    assert key
    assert (tmp_path / KEY_FILE_NAME).read_text().strip() == key
