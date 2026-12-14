"""Config flow for MELAG instruments."""

import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import homeassistant.helpers.config_validation as cv

from .api import CannotConnect, MelagClient, normalize_host_port
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .parser import MelagSnapshot, NotMelagDevice

_LOGGER = logging.getLogger(__name__)
_SERIAL_RE = re.compile(r"^\d{6}-[A-Z0-9]+$", re.IGNORECASE)

_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_PORT, default=DEFAULT_PORT): cv.port,
    }
)


async def _async_read(
    hass: HomeAssistant, host: str, port: int
) -> tuple[str, int, MelagSnapshot]:
    """Read one instrument and return its normalized address."""
    normalized_host, normalized_port = normalize_host_port(host, port)
    client = MelagClient(
        async_get_clientsession(hass), normalized_host, normalized_port
    )
    snapshot = await client.async_fetch()
    return normalized_host, normalized_port, snapshot


class MelagConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for a MELAG instrument."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the instrument address."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                host, port, snapshot = await _async_read(
                    self.hass, user_input[CONF_HOST], user_input[CONF_PORT]
                )
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except NotMelagDevice:
                errors["base"] = "not_melag"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error talking to a MELAG device")
                errors["base"] = "unknown"
            else:
                unique_id = snapshot.serial or f"{snapshot.model}-{host}"
                await self.async_set_unique_id(unique_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=snapshot.model,
                    data={CONF_HOST: host, CONF_PORT: port},
                )

        return self.async_show_form(
            step_id="user", data_schema=_USER_SCHEMA, errors=errors
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Update the address of an already configured instrument."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                host, port, snapshot = await _async_read(
                    self.hass, user_input[CONF_HOST], user_input[CONF_PORT]
                )
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except NotMelagDevice:
                errors["base"] = "not_melag"
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Unexpected error talking to a MELAG device")
                errors["base"] = "unknown"
            else:
                if _is_different_instrument(entry, snapshot):
                    errors["base"] = "wrong_device"
                else:
                    return self.async_update_reload_and_abort(
                        entry,
                        data_updates={CONF_HOST: host, CONF_PORT: port},
                    )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default=entry.data[CONF_HOST]): str,
                    vol.Required(CONF_PORT, default=entry.data[CONF_PORT]): cv.port,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        _config_entry: ConfigEntry,
    ) -> OptionsFlow:
        """Create the options flow."""
        return MelagOptionsFlow()


class MelagOptionsFlow(OptionsFlow):
    """Change how often the instrument is polled."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL,
                        default=self.config_entry.options.get(
                            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
                        ),
                    ): vol.All(
                        vol.Coerce(int),
                        vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                    ),
                }
            ),
        )


def _is_different_instrument(entry: ConfigEntry, snapshot: MelagSnapshot) -> bool:
    """Return True when the new address belongs to another serial number."""
    current = entry.unique_id or ""
    if not snapshot.serial or not _SERIAL_RE.match(current):
        return False
    return snapshot.serial.upper() != current.upper()
