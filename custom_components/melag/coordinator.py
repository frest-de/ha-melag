"""Data update coordinator for MELAG instruments."""

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import CannotConnect, MelagClient
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    KEY_ELAPSED,
    KEY_REMAINING,
    scan_interval,
)
from .parser import MelagSnapshot, NotMelagDevice
from .progress import CycleProgress, progress_from_times

_LOGGER = logging.getLogger(__name__)

_KNOWN_MARKERS = {
    "ABORT",
    "DOOR",
    "ERROR",
    "FAULT",
    "IDLE",
    "PROGLAUF_ENDE",
    "PROGLAUF_PROG",
    "PROGRAM",
    "READY",
    "RUNNING",
    "STANDBY",
    "STATUS",
    "SUCCESS",
    "WARNING",
}


class MelagCoordinator(DataUpdateCoordinator[MelagSnapshot]):
    """Poll one MELAG instrument."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: MelagClient,
    ) -> None:
        """Create the coordinator."""
        self.client = client
        self._cycle = CycleProgress()
        self.program_progress: int | None = None
        self._reported_markers: set[str] = set()
        interval: timedelta = scan_interval(
            entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        )
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {client.host}",
            update_interval=interval,
            config_entry=entry,
        )

    async def _async_update_data(self) -> MelagSnapshot:
        """Fetch the instrument and map connection errors to update failures."""
        try:
            snapshot = await self.client.async_fetch()
        except CannotConnect as err:
            raise UpdateFailed(str(err)) from err
        except NotMelagDevice as err:
            raise UpdateFailed("Response is not a MELAG web interface") from err

        elapsed = snapshot.values.get(KEY_ELAPSED)
        remaining = snapshot.values.get(KEY_REMAINING)
        direct = progress_from_times(
            elapsed if isinstance(elapsed, int) else None,
            remaining if isinstance(remaining, int) else None,
        )
        self.program_progress = (
            direct
            if direct is not None
            else self._cycle.update(
                snapshot.state,
                remaining if isinstance(remaining, int) else None,
            )
        )
        marker = snapshot.page_marker
        if (
            marker
            and marker.upper() not in _KNOWN_MARKERS
            and marker not in self._reported_markers
        ):
            self._reported_markers.add(marker)
            _LOGGER.info(
                "Unrecognized page marker %s on %s; mapped state is %s",
                marker,
                snapshot.model,
                snapshot.state,
            )
        return snapshot
