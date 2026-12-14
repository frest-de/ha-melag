"""Unofficial Home Assistant integration for MELAG instruments."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import MelagClient, normalize_host_port
from .const import DEFAULT_PORT, PLATFORMS
from .coordinator import MelagCoordinator
from .frontend import async_register_card
from .reload import async_register, async_setup_entry_done, async_unload_entry_done

_PLATFORMS: list[Platform] = list(PLATFORMS)


async def async_setup(hass: HomeAssistant, _config: ConfigType) -> bool:
    """Register the dashboard card once for this Home Assistant instance."""
    async_register(hass)
    await async_register_card(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a MELAG instrument from a config entry."""
    host, port = normalize_host_port(
        entry.data[CONF_HOST],
        entry.data.get(CONF_PORT, DEFAULT_PORT),
    )
    client = MelagClient(async_get_clientsession(hass), host, port)
    coordinator = MelagCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, _PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await async_setup_entry_done(hass)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a MELAG config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, _PLATFORMS)
    if unloaded:
        async_unload_entry_done(hass, entry)
    return unloaded


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
