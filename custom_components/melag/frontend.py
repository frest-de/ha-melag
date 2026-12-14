"""Serve the dashboard card and register it with Lovelace."""

from datetime import datetime
import logging
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_call_later

from .const import CARD_FILENAME, CARD_URL, DATA_CARD_REGISTERED, VERSION

_LOGGER = logging.getLogger(__name__)
_MODULE_PATH = f"{CARD_URL}/{CARD_FILENAME}"
_MODULE_URL = f"{_MODULE_PATH}?v={VERSION}"


def _drop_stale_card_urls(hass: HomeAssistant) -> None:
    """Drop older card modules so a browser reload uses the current file."""
    extra = hass.data.get("frontend_extra_js_url")
    if not isinstance(extra, set):
        return
    stale = [
        url
        for url in extra
        if url.split("?", 1)[0] == _MODULE_PATH and url != _MODULE_URL
    ]
    for url in stale:
        extra.discard(url)


async def async_register_card(hass: HomeAssistant) -> None:
    """Make the card available in the dashboard card picker."""
    if not hass.data.get(DATA_CARD_REGISTERED):
        hass.data[DATA_CARD_REGISTERED] = True
    try:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_URL, Path(__file__).parent / "www", False)]
        )
    except RuntimeError:
        _LOGGER.debug("Card path is already registered")
    _drop_stale_card_urls(hass)
    add_extra_js_url(hass, _MODULE_URL)

    lovelace = hass.data.get("lovelace")
    if lovelace is None or getattr(lovelace, "mode", None) != "storage":
        return
    await _ensure_when_loaded(hass, lovelace, 0)


async def _ensure_when_loaded(
    hass: HomeAssistant, lovelace: object, attempt: int
) -> None:
    """Add the module once Lovelace resources have finished loading."""
    resources = getattr(lovelace, "resources", None)
    if resources is None or not resources.loaded:
        if attempt >= 12:
            return

        async def _retry(_now: datetime) -> None:
            await _ensure_when_loaded(hass, lovelace, attempt + 1)

        async_call_later(hass, 5, _retry)
        return

    wanted = _MODULE_URL
    for item in resources.async_items():
        url = str(item.get("url", ""))
        if url.split("?", 1)[0] != _MODULE_PATH:
            continue
        if url != wanted:
            await resources.async_update_item(
                item["id"],
                {"res_type": "module", "url": wanted},
            )
            _LOGGER.debug("Updated dashboard card resource to %s", VERSION)
        return
    await resources.async_create_item({"res_type": "module", "url": wanted})
    _LOGGER.debug("Registered dashboard card resource %s", VERSION)
