"""Read device metadata without using the deprecated mapping API."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from homeassistant.helpers.device_registry import DeviceInfo


def device_info_dict(info: DeviceInfo) -> dict[str, Any]:
    """Return only the fields set on old and new Home Assistant versions."""
    if isinstance(info, dict):
        return dict(info)
    return info.as_dict()
