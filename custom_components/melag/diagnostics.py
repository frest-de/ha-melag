"""Diagnostics support for MELAG."""

from datetime import date, datetime
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .coordinator import MelagCoordinator

TO_REDACT = {CONF_HOST, "serial_number", "unique_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator: MelagCoordinator = entry.runtime_data
    data = coordinator.data
    return async_redact_data(
        {
            "config_entry": entry.as_dict(),
            "device": {
                "device_type": data.device_type,
                "model": data.model,
                "serial_number": data.serial,
                "firmware": data.firmware,
                "state": data.state,
                "program": data.program,
                "messages": list(data.messages),
                "warning_code": data.warning_code,
                "page_marker": data.page_marker,
                "device_time": _json_ready(data.device_time),
                "values": {
                    key: _json_ready(value) for key, value in data.values.items()
                },
                "info": data.info,
                "unmapped": data.unmapped,
            },
        },
        TO_REDACT,
    )


def _json_ready(value: object) -> object:
    """Convert dates so the diagnostics payload can be serialized."""
    if isinstance(value, datetime | date):
        return value.isoformat()
    return value
