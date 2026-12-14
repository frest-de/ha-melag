"""Binary sensors for MELAG instruments."""

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import STATE_ABORTED, STATE_FAULT, STATE_RUNNING, STATE_WARNING
from .coordinator import MelagCoordinator
from .entity import MelagEntity
from .parser import MelagSnapshot

_PROBLEM_STATES = {STATE_WARNING, STATE_FAULT, STATE_ABORTED}


@dataclass(frozen=True, kw_only=True)
class MelagBinaryDescription(BinarySensorEntityDescription):
    """MELAG binary sensor description."""

    is_on_fn: Callable[[MelagSnapshot], bool]


BINARY_SENSORS: tuple[MelagBinaryDescription, ...] = (
    MelagBinaryDescription(
        key="running",
        translation_key="running",
        name="Program running",
        device_class=BinarySensorDeviceClass.RUNNING,
        is_on_fn=lambda data: data.state == STATE_RUNNING,
    ),
    MelagBinaryDescription(
        key="problem",
        translation_key="problem",
        name="Attention",
        device_class=BinarySensorDeviceClass.PROBLEM,
        is_on_fn=lambda data: data.state in _PROBLEM_STATES,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the binary sensors."""
    coordinator: MelagCoordinator = entry.runtime_data
    async_add_entities(
        MelagBinarySensor(coordinator, description) for description in BINARY_SENSORS
    )


class MelagBinarySensor(MelagEntity, BinarySensorEntity):
    """On/off state derived from the instrument page."""

    entity_description: MelagBinaryDescription

    def __init__(
        self,
        coordinator: MelagCoordinator,
        description: MelagBinaryDescription,
    ) -> None:
        """Create the binary sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Return True when the condition is active."""
        return self.entity_description.is_on_fn(self.coordinator.data)
