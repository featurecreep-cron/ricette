import pytest

from tests.system.stack import build_image


@pytest.fixture(scope="session")
def image() -> str:
    return build_image()
