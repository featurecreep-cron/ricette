"""Django's signing key: the operator's SECRET_KEY when supplied, otherwise a key generated once
into the app's data directory and read back on every later start."""

import os
import secrets
import tempfile
from dataclasses import dataclass
from pathlib import Path

KEY_FILE_NAME = "secret_key"


@dataclass(frozen=True)
class SecretKey:
    value: str
    path: Path | None
    """The key file the value came from, or None when the operator supplied SECRET_KEY."""
    generated: bool
    """Whether this call created the key file."""


def load_or_create_secret_key(data_dir: Path, supplied: str | None) -> SecretKey:
    """The supplied key when it is non-empty; otherwise the key in `data_dir`, created if absent.

    Creation is atomic and never replaces an existing file, so processes starting together
    all end up with the one key that was written first. The file is readable by its owner only.
    """
    if supplied:
        return SecretKey(value=supplied, path=None, generated=False)
    key_file = data_dir / KEY_FILE_NAME
    generated = False
    if not key_file.exists():
        data_dir.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=data_dir, prefix=".secret_key-")
        try:
            with os.fdopen(fd, "w") as out:
                out.write(secrets.token_urlsafe(64) + "\n")
            os.link(temp, key_file)
            generated = True
        except FileExistsError:
            pass
        finally:
            os.unlink(temp)
    value = key_file.read_text().strip()
    if not value:
        raise ValueError(f"{key_file} is empty; delete it to have a new key generated, or set SECRET_KEY")
    return SecretKey(value=value, path=key_file, generated=generated)
