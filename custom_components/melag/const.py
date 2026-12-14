"""Constants for the MELAG integration."""

from datetime import timedelta

from homeassistant.const import Platform

DOMAIN = "melag"
VERSION = "0.2.6"

CARD_FILENAME = "melag-card.js"
CARD_URL = "/melag_card"
DATA_CARD_REGISTERED = "melag_card_registered"

CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_PORT = 80
DEFAULT_SCAN_INTERVAL = 15
MANUFACTURER = "MELAG"
MAX_SCAN_INTERVAL = 300
MIN_SCAN_INTERVAL = 10

# The embedded web servers are slow; never send more than two requests at once.
MAX_PARALLEL_REQUESTS = 2
REQUEST_TIMEOUT = 10
CONNECT_TIMEOUT = 5
RETRY_DELAY = 1.0
# Seconds the start page (model, serial) is reused before it is read again.
INDEX_REFRESH_SECONDS = 3600
# Seconds a page that failed once may be replaced by its last good copy.
STALE_PAGE_SECONDS = 300
MAX_STATE_LENGTH = 255

DEVICE_AUTOCLAVE = "autoclave"
DEVICE_MELATHERM = "melatherm"

STATE_ABORTED = "aborted"
STATE_DOOR = "door_open"
STATE_FAULT = "fault"
STATE_FINISHED = "finished"
STATE_IDLE = "idle"
STATE_RUNNING = "running"
STATE_UNKNOWN = "unknown"
STATE_WARNING = "warning"

KEY_A0 = "a0"
KEY_AIR_PRESSURE = "air_pressure"
KEY_BATCH_DAY = "batch_day"
KEY_BATCH_SUCCESS = "batch_success"
KEY_BATCH_TOTAL = "batch_total"
KEY_CHAMBER_PRESSURE = "chamber_pressure"
KEY_CHAMBER_PRESSURE_ABS = "chamber_pressure_absolute"
KEY_CHAMBER_TEMP = "chamber_temperature"
KEY_CHAMBER_TEMP_PROTOCOL = "chamber_temperature_protocol"
KEY_CONDUCTIVITY = "conductivity"
KEY_CONDUCTIVITY_INLET = "conductivity_inlet"
KEY_CONDUCTIVITY_SUMP = "conductivity_sump"
KEY_CURRENT = "current"
KEY_DRYING_TEMP = "drying_temperature"
KEY_ELAPSED = "elapsed_minutes"
KEY_FREQUENCY = "frequency"
KEY_HEATSINK_TEMP = "heatsink_temperature"
KEY_HOLD = "hold_time"
KEY_LEVEL_PRESSURE = "level_pressure"
KEY_LIQUOR = "liquor_amount"
KEY_MAINT_COUNTER = "maintenance_counter"
KEY_MAINT_DATE = "maintenance_date"
KEY_MESSAGE = "message"
KEY_PARTIAL_CYCLE = "partial_cycle"
KEY_PLATEAU = "plateau_time"
KEY_POWER_ON_HOURS = "power_on_hours"
KEY_PROCESS_HOURS = "process_hours"
KEY_PROGRAM = "program"
KEY_PROGRESS = "program_progress"
KEY_PROTOCOLS_FREE = "protocols_free"
KEY_PROTOCOLS_USED = "protocols_used"
KEY_REMAINING = "remaining_minutes"
KEY_RINSE_COUNT = "rinse_count"
KEY_RINSE_PRESSURE = "rinse_pressure"
KEY_RINSE_VALUE = "rinse_value"
KEY_RINSE_VALUE_2 = "rinse_value_2"
KEY_STATUS = "status"
KEY_TEMP_TKP = "temperature_tkp"
KEY_TEMP_TKW = "temperature_tkw"
KEY_TEMP_TMA = "temperature_tma"
KEY_VOLTAGE = "voltage"
KEY_WARNING_CODE = "warning_code"

INFO_DISPLAY_FW = "display_firmware"
INFO_FIRMWARE = "firmware"
INFO_FIRMWARE_DATE = "firmware_date"
INFO_PARAMETER = "parameter_version"
INFO_PARAMETER_DATE = "parameter_date"
INFO_UI = "ui_version"
INFO_UI_DATE = "ui_date"
INFO_YEAR = "year"

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]


def scan_interval_seconds(value: object) -> int:
    """Return a scan interval clamped to the supported range."""
    if isinstance(value, bool) or not isinstance(value, int | str):
        return DEFAULT_SCAN_INTERVAL
    try:
        seconds = int(value)
    except ValueError:
        return DEFAULT_SCAN_INTERVAL
    return min(max(seconds, MIN_SCAN_INTERVAL), MAX_SCAN_INTERVAL)


def scan_interval(value: object) -> timedelta:
    """Return the update interval for a config entry option."""
    return timedelta(seconds=scan_interval_seconds(value))
