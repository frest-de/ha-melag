"""Sensors for MELAG instruments."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    UnitOfConductivity,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfFrequency,
    UnitOfPressure,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DEVICE_AUTOCLAVE,
    DEVICE_MELATHERM,
    INFO_DISPLAY_FW,
    INFO_FIRMWARE_DATE,
    INFO_PARAMETER,
    INFO_PARAMETER_DATE,
    INFO_UI,
    INFO_UI_DATE,
    INFO_YEAR,
    KEY_A0,
    KEY_AIR_PRESSURE,
    KEY_BATCH_DAY,
    KEY_BATCH_SUCCESS,
    KEY_BATCH_TOTAL,
    KEY_CHAMBER_PRESSURE,
    KEY_CHAMBER_PRESSURE_ABS,
    KEY_CHAMBER_TEMP,
    KEY_CHAMBER_TEMP_PROTOCOL,
    KEY_CONDUCTIVITY,
    KEY_CONDUCTIVITY_INLET,
    KEY_CONDUCTIVITY_SUMP,
    KEY_CURRENT,
    KEY_DRYING_TEMP,
    KEY_ELAPSED,
    KEY_FREQUENCY,
    KEY_HEATSINK_TEMP,
    KEY_HOLD,
    KEY_LEVEL_PRESSURE,
    KEY_LIQUOR,
    KEY_MAINT_COUNTER,
    KEY_MAINT_DATE,
    KEY_MESSAGE,
    KEY_PARTIAL_CYCLE,
    KEY_PLATEAU,
    KEY_POWER_ON_HOURS,
    KEY_PROCESS_HOURS,
    KEY_PROGRAM,
    KEY_PROGRESS,
    KEY_PROTOCOLS_FREE,
    KEY_PROTOCOLS_USED,
    KEY_REMAINING,
    KEY_RINSE_COUNT,
    KEY_RINSE_PRESSURE,
    KEY_RINSE_VALUE,
    KEY_RINSE_VALUE_2,
    KEY_STATUS,
    KEY_TEMP_TKP,
    KEY_TEMP_TKW,
    KEY_TEMP_TMA,
    KEY_VOLTAGE,
    KEY_WARNING_CODE,
    MAX_STATE_LENGTH,
    STATE_ABORTED,
    STATE_DOOR,
    STATE_FAULT,
    STATE_FINISHED,
    STATE_IDLE,
    STATE_RUNNING,
    STATE_UNKNOWN,
    STATE_WARNING,
)
from .coordinator import MelagCoordinator
from .entity import MelagEntity
from .parser import MelagSnapshot

STATUS_OPTIONS = [
    STATE_IDLE,
    STATE_RUNNING,
    STATE_FINISHED,
    STATE_WARNING,
    STATE_FAULT,
    STATE_ABORTED,
    STATE_DOOR,
    STATE_UNKNOWN,
]


@dataclass(frozen=True, kw_only=True)
class MelagSensorDescription(SensorEntityDescription):
    """MELAG sensor description."""

    value_fn: Callable[[MelagSnapshot], object]
    devices: frozenset[str] | None = None


def _value(key: str) -> Callable[[MelagSnapshot], object]:
    """Return a reader for one parsed measurement."""

    def _read(data: MelagSnapshot) -> object:
        """Return the measurement stored under the key."""
        return data.values.get(key)

    return _read


SENSORS: tuple[MelagSensorDescription, ...] = (
    MelagSensorDescription(
        key=KEY_STATUS,
        translation_key=KEY_STATUS,
        name="Status",
        device_class=SensorDeviceClass.ENUM,
        options=STATUS_OPTIONS,
        icon="mdi:information-outline",
        value_fn=lambda data: data.state,
    ),
    MelagSensorDescription(
        key=KEY_MESSAGE,
        translation_key=KEY_MESSAGE,
        name="Message",
        icon="mdi:message-text-outline",
        value_fn=lambda data: data.message,
    ),
    MelagSensorDescription(
        key=KEY_PROGRAM,
        translation_key=KEY_PROGRAM,
        name="Program",
        icon="mdi:playlist-play",
        value_fn=lambda data: data.program,
    ),
    MelagSensorDescription(
        key=KEY_PROGRESS,
        translation_key=KEY_PROGRESS,
        name="Program progress",
        native_unit_of_measurement=PERCENTAGE,
        suggested_display_precision=0,
        icon="mdi:progress-clock",
        value_fn=lambda data: None,
    ),
    MelagSensorDescription(
        key=KEY_WARNING_CODE,
        translation_key=KEY_WARNING_CODE,
        name="Warning code",
        icon="mdi:alert-box-outline",
        value_fn=lambda data: data.warning_code,
    ),
    MelagSensorDescription(
        key=KEY_BATCH_DAY,
        translation_key=KEY_BATCH_DAY,
        name="Daily batches",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_value(KEY_BATCH_DAY),
    ),
    MelagSensorDescription(
        key=KEY_BATCH_TOTAL,
        translation_key=KEY_BATCH_TOTAL,
        name="Total batches",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_value(KEY_BATCH_TOTAL),
    ),
    MelagSensorDescription(
        key=KEY_BATCH_SUCCESS,
        translation_key=KEY_BATCH_SUCCESS,
        name="Successful batches",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_value(KEY_BATCH_SUCCESS),
        devices=frozenset({DEVICE_AUTOCLAVE, DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_MAINT_COUNTER,
        translation_key=KEY_MAINT_COUNTER,
        name="Maintenance counter",
        icon="mdi:wrench-clock",
        value_fn=_value(KEY_MAINT_COUNTER),
    ),
    MelagSensorDescription(
        key=KEY_MAINT_DATE,
        translation_key=KEY_MAINT_DATE,
        name="Maintenance date",
        device_class=SensorDeviceClass.DATE,
        icon="mdi:calendar",
        value_fn=_value(KEY_MAINT_DATE),
    ),
    MelagSensorDescription(
        key=KEY_CHAMBER_TEMP,
        translation_key=KEY_CHAMBER_TEMP,
        name="Chamber temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_value(KEY_CHAMBER_TEMP),
    ),
    MelagSensorDescription(
        key=KEY_CHAMBER_PRESSURE,
        translation_key=KEY_CHAMBER_PRESSURE,
        name="Chamber pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.BAR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=_value(KEY_CHAMBER_PRESSURE),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_CONDUCTIVITY,
        translation_key=KEY_CONDUCTIVITY,
        name="Conductivity",
        device_class=SensorDeviceClass.CONDUCTIVITY,
        native_unit_of_measurement=UnitOfConductivity.MICROSIEMENS_PER_CM,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_value(KEY_CONDUCTIVITY),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_A0,
        translation_key=KEY_A0,
        name="A0 value",
        icon="mdi:bacteria-outline",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=_value(KEY_A0),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_CONDUCTIVITY_SUMP,
        translation_key=KEY_CONDUCTIVITY_SUMP,
        name="Sump conductivity",
        device_class=SensorDeviceClass.CONDUCTIVITY,
        native_unit_of_measurement=UnitOfConductivity.MICROSIEMENS_PER_CM,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_value(KEY_CONDUCTIVITY_SUMP),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_CHAMBER_TEMP_PROTOCOL,
        translation_key=KEY_CHAMBER_TEMP_PROTOCOL,
        name="Chamber temperature protocol",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_CHAMBER_TEMP_PROTOCOL),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_HEATSINK_TEMP,
        translation_key=KEY_HEATSINK_TEMP,
        name="Heat sink temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_HEATSINK_TEMP),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_DRYING_TEMP,
        translation_key=KEY_DRYING_TEMP,
        name="Drying temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_DRYING_TEMP),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_RINSE_PRESSURE,
        translation_key=KEY_RINSE_PRESSURE,
        name="Rinse pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.MBAR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_RINSE_PRESSURE),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_LEVEL_PRESSURE,
        translation_key=KEY_LEVEL_PRESSURE,
        name="Chamber level pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.MBAR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_LEVEL_PRESSURE),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_CONDUCTIVITY_INLET,
        translation_key=KEY_CONDUCTIVITY_INLET,
        name="Inlet conductivity",
        device_class=SensorDeviceClass.CONDUCTIVITY,
        native_unit_of_measurement=UnitOfConductivity.MICROSIEMENS_PER_CM,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_CONDUCTIVITY_INLET),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_LIQUOR,
        translation_key=KEY_LIQUOR,
        name="Liquor amount",
        icon="mdi:cup-water",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_LIQUOR),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_TEMP_TKP,
        translation_key=KEY_TEMP_TKP,
        name="Temperature TKP",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_TEMP_TKP),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_TEMP_TMA,
        translation_key=KEY_TEMP_TMA,
        name="Temperature TMA",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_TEMP_TMA),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_TEMP_TKW,
        translation_key=KEY_TEMP_TKW,
        name="Temperature TKW",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_TEMP_TKW),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_CHAMBER_PRESSURE_ABS,
        translation_key=KEY_CHAMBER_PRESSURE_ABS,
        name="Absolute chamber pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.MBAR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_CHAMBER_PRESSURE_ABS),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_AIR_PRESSURE,
        translation_key=KEY_AIR_PRESSURE,
        name="Air pressure",
        device_class=SensorDeviceClass.PRESSURE,
        native_unit_of_measurement=UnitOfPressure.MBAR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_AIR_PRESSURE),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_RINSE_VALUE,
        translation_key=KEY_RINSE_VALUE,
        name="Rinse value",
        device_class=SensorDeviceClass.CONDUCTIVITY,
        native_unit_of_measurement=UnitOfConductivity.MICROSIEMENS_PER_CM,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_RINSE_VALUE),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_RINSE_VALUE_2,
        translation_key=KEY_RINSE_VALUE_2,
        name="Rinse value 2",
        icon="mdi:water-sync",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_RINSE_VALUE_2),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_RINSE_COUNT,
        translation_key=KEY_RINSE_COUNT,
        name="Rinse count",
        icon="mdi:counter",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_RINSE_COUNT),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_POWER_ON_HOURS,
        translation_key=KEY_POWER_ON_HOURS,
        name="Power-on time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_POWER_ON_HOURS),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_PROCESS_HOURS,
        translation_key=KEY_PROCESS_HOURS,
        name="Process time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_PROCESS_HOURS),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_PLATEAU,
        translation_key=KEY_PLATEAU,
        name="Plateau time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        icon="mdi:timer-outline",
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_PLATEAU),
        devices=frozenset({DEVICE_AUTOCLAVE}),
    ),
    MelagSensorDescription(
        key=KEY_REMAINING,
        translation_key=KEY_REMAINING,
        name="Time remaining",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        icon="mdi:timer-sand",
        suggested_display_precision=0,
        value_fn=_value(KEY_REMAINING),
    ),
    MelagSensorDescription(
        key=KEY_ELAPSED,
        translation_key=KEY_ELAPSED,
        name="Elapsed time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        icon="mdi:timer-outline",
        suggested_display_precision=0,
        value_fn=_value(KEY_ELAPSED),
    ),
    MelagSensorDescription(
        key=KEY_HOLD,
        translation_key=KEY_HOLD,
        name="Hold time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        icon="mdi:timer-outline",
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_HOLD),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_PARTIAL_CYCLE,
        translation_key=KEY_PARTIAL_CYCLE,
        name="Partial cycle",
        icon="mdi:format-list-numbered",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_PARTIAL_CYCLE),
    ),
    MelagSensorDescription(
        key=KEY_VOLTAGE,
        translation_key=KEY_VOLTAGE,
        name="Supply voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_VOLTAGE),
    ),
    MelagSensorDescription(
        key=KEY_CURRENT,
        translation_key=KEY_CURRENT,
        name="Current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_CURRENT),
    ),
    MelagSensorDescription(
        key=KEY_FREQUENCY,
        translation_key=KEY_FREQUENCY,
        name="Mains frequency",
        device_class=SensorDeviceClass.FREQUENCY,
        native_unit_of_measurement=UnitOfFrequency.HERTZ,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_FREQUENCY),
        devices=frozenset({DEVICE_MELATHERM}),
    ),
    MelagSensorDescription(
        key=KEY_PROTOCOLS_USED,
        translation_key=KEY_PROTOCOLS_USED,
        name="Stored protocols",
        icon="mdi:file-document-multiple-outline",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_PROTOCOLS_USED),
    ),
    MelagSensorDescription(
        key=KEY_PROTOCOLS_FREE,
        translation_key=KEY_PROTOCOLS_FREE,
        name="Free protocol memory",
        icon="mdi:file-document-outline",
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_value(KEY_PROTOCOLS_FREE),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create sensors for the instrument family that was detected."""
    coordinator: MelagCoordinator = entry.runtime_data
    device_type = coordinator.data.device_type
    async_add_entities(
        MelagSensor(coordinator, description)
        for description in SENSORS
        if description.devices is None or device_type in description.devices
    )


class MelagSensor(MelagEntity, SensorEntity):
    """One measurement or text value from the instrument."""

    entity_description: MelagSensorDescription

    def __init__(
        self,
        coordinator: MelagCoordinator,
        description: MelagSensorDescription,
    ) -> None:
        """Create the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> object:
        """Return the current value."""
        if self.entity_description.key == KEY_PROGRESS:
            return self.coordinator.program_progress
        value = self.entity_description.value_fn(self.coordinator.data)
        if self.entity_description.device_class == SensorDeviceClass.DATE:
            return value if isinstance(value, date) else None
        if isinstance(value, str):
            value = value.strip()
            if len(value) > MAX_STATE_LENGTH:
                return f"{value[: MAX_STATE_LENGTH - 1]}…"
            return value or None
        return value

    @property
    def extra_state_attributes(self) -> dict[str, object] | None:
        """Expose software versions and still-unmapped rows on the status sensor."""
        if self.entity_description.key != KEY_STATUS:
            return None
        data = self.coordinator.data
        attributes: dict[str, object] = {
            "device_type": data.device_type,
            "page_marker": data.page_marker,
            "device_time": data.device_time.isoformat(timespec="minutes")
            if isinstance(data.device_time, datetime)
            else None,
            INFO_YEAR: data.info.get(INFO_YEAR),
            INFO_FIRMWARE_DATE: data.info.get(INFO_FIRMWARE_DATE),
            INFO_PARAMETER: data.info.get(INFO_PARAMETER),
            INFO_PARAMETER_DATE: data.info.get(INFO_PARAMETER_DATE),
            INFO_UI: data.info.get(INFO_UI),
            INFO_UI_DATE: data.info.get(INFO_UI_DATE),
            INFO_DISPLAY_FW: data.info.get(INFO_DISPLAY_FW),
        }
        if data.unmapped:
            attributes["unmapped"] = data.unmapped
        return {
            key: value.isoformat() if isinstance(value, date) else value
            for key, value in attributes.items()
            if value not in (None, "", {})
        }
