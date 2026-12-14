"""Expose the same test helpers from either Home Assistant fixture package."""

from importlib.util import find_spec

if find_spec("pytest_homeassistant") is None:
    from pytest_homeassistant_custom_component.common import (
        MockConfigEntry,
        MockModule,
        mock_component,
        mock_integration,
    )
else:
    from pytest_homeassistant.common import (
        MockConfigEntry,
        MockModule,
        mock_component,
        mock_integration,
    )

__all__ = ("MockConfigEntry", "MockModule", "mock_component", "mock_integration")
