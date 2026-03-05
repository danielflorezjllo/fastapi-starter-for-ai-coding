"""Root-level pytest configuration.

Provides project-wide fixtures available to all test files.
Ensures proper test isolation and shared setup across the test suite.
"""

import os
from collections.abc import Generator
from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def _isolate_settings_cache() -> Generator[None, None, None]:
    """Clear the Settings lru_cache between tests.

    Prevents environment variable leakage across tests by ensuring
    each test gets a fresh Settings instance.
    """
    from app.core.config import get_settings

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def env_override() -> Generator[dict[str, str], None, None]:
    """Provide a mutable dict for overriding environment variables.

    Usage::

        def test_something(env_override):
            env_override["MY_VAR"] = "value"
            # test code that reads MY_VAR
    """
    overrides: dict[str, str] = {}
    with patch.dict(os.environ, overrides):
        yield overrides
