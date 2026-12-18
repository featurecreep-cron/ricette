"""Settings for in-process server tests: a fixed PUBLIC_URL and trusted-proxy list.

The values are assigned, not defaulted, so the tests assert the same address whatever
PUBLIC_URL or TRUSTED_PROXIES the calling environment exports.
"""

import os
from pathlib import Path

os.environ["PUBLIC_URL"] = "https://ricette.example/"
os.environ["TRUSTED_PROXIES"] = "10.0.0.0/8"
os.environ["SECRET_KEY"] = "test-only-secret-key"
os.environ["RICETTE_SPA_DIR"] = str(Path(__file__).parent / "fixtures" / "spa")

from ricette.settings import *  # noqa: E402,F403
