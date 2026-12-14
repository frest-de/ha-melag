"""Shared entity base for MELAG devices."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEFAULT_PORT, DOMAIN, MANUFACTURER
from .coordinator import MelagCoordinator


class MelagEntity(CoordinatorEntity[MelagCoordinator]):
    """Base entity bound to one instrument."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: MelagCoordinator, key: str) -> None:
        """Create the entity and a stable unique id."""
        super().__init__(coordinator)
        data = coordinator.data
        identity = data.serial or coordinator.config_entry.entry_id
        self._attr_unique_id = f"{identity}_{key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return the instrument recorded in the device registry."""
        data = self.coordinator.data
        entry = self.coordinator.config_entry
        host, port = self.coordinator.client.host, self.coordinator.client.port
        url = f"http://{host}" if port == DEFAULT_PORT else f"http://{host}:{port}"
        return DeviceInfo(
            identifiers={(DOMAIN, data.serial or entry.entry_id)},
            manufacturer=MANUFACTURER,
            model=data.model,
            name=data.model,
            sw_version=data.firmware,
            serial_number=data.serial,
            configuration_url=url,
        )
