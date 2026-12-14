"""Parse the HTML pages served by MELAG web interfaces.

MELAtherm and Vacuklav devices use the same idea (a small web server with
standby.htm and status.htm) but they reuse numeric font ids for different
measurements. Maps are therefore selected by device type.

The server sends German labels. The browser translates them locally, so the
HTML fetched by Home Assistant stays German even if the browser is set to
English.
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from html import unescape
import re
from typing import Any

from .const import (
    DEVICE_AUTOCLAVE,
    DEVICE_MELATHERM,
    INFO_DISPLAY_FW,
    INFO_FIRMWARE,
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
    KEY_PARTIAL_CYCLE,
    KEY_PLATEAU,
    KEY_POWER_ON_HOURS,
    KEY_PROCESS_HOURS,
    KEY_PROTOCOLS_FREE,
    KEY_PROTOCOLS_USED,
    KEY_REMAINING,
    KEY_RINSE_COUNT,
    KEY_RINSE_PRESSURE,
    KEY_RINSE_VALUE,
    KEY_RINSE_VALUE_2,
    KEY_TEMP_TKP,
    KEY_TEMP_TKW,
    KEY_TEMP_TMA,
    KEY_VOLTAGE,
    STATE_ABORTED,
    STATE_DOOR,
    STATE_FAULT,
    STATE_FINISHED,
    STATE_IDLE,
    STATE_RUNNING,
    STATE_UNKNOWN,
    STATE_WARNING,
)

_KIND_INT = "int"
_KIND_DATE = "date"
_KIND_TEXT = "text"
_KIND_NUMBER = "number"

FIELD_KINDS: dict[str, str] = {
    KEY_CHAMBER_TEMP: _KIND_NUMBER,
    KEY_CHAMBER_TEMP_PROTOCOL: _KIND_NUMBER,
    KEY_TEMP_TKP: _KIND_NUMBER,
    KEY_TEMP_TMA: _KIND_NUMBER,
    KEY_TEMP_TKW: _KIND_NUMBER,
    KEY_HEATSINK_TEMP: _KIND_NUMBER,
    KEY_DRYING_TEMP: _KIND_NUMBER,
    KEY_CHAMBER_PRESSURE: _KIND_NUMBER,
    KEY_CHAMBER_PRESSURE_ABS: _KIND_NUMBER,
    KEY_AIR_PRESSURE: _KIND_NUMBER,
    KEY_RINSE_PRESSURE: _KIND_NUMBER,
    KEY_LEVEL_PRESSURE: _KIND_NUMBER,
    KEY_CONDUCTIVITY: _KIND_NUMBER,
    KEY_CONDUCTIVITY_SUMP: _KIND_NUMBER,
    KEY_CONDUCTIVITY_INLET: _KIND_NUMBER,
    KEY_A0: _KIND_NUMBER,
    KEY_VOLTAGE: _KIND_NUMBER,
    KEY_CURRENT: _KIND_NUMBER,
    KEY_FREQUENCY: _KIND_NUMBER,
    KEY_BATCH_DAY: _KIND_INT,
    KEY_BATCH_TOTAL: _KIND_INT,
    KEY_BATCH_SUCCESS: _KIND_INT,
    KEY_MAINT_COUNTER: _KIND_INT,
    KEY_MAINT_DATE: _KIND_DATE,
    KEY_PROTOCOLS_USED: _KIND_INT,
    KEY_PROTOCOLS_FREE: _KIND_INT,
    KEY_POWER_ON_HOURS: _KIND_NUMBER,
    KEY_PROCESS_HOURS: _KIND_NUMBER,
    KEY_RINSE_VALUE: _KIND_NUMBER,
    KEY_RINSE_VALUE_2: _KIND_NUMBER,
    KEY_RINSE_COUNT: _KIND_INT,
    KEY_ELAPSED: _KIND_INT,
    KEY_HOLD: _KIND_INT,
    KEY_REMAINING: _KIND_INT,
    KEY_PARTIAL_CYCLE: _KIND_TEXT,
    KEY_PLATEAU: _KIND_NUMBER,
    KEY_LIQUOR: _KIND_NUMBER,
}

# target is "value", "info", "serial" or "program"
_FieldTarget = tuple[str, str]

# Same ids, different meanings. Do not merge these maps.
_MELATHERM_FIELDS: dict[str, _FieldTarget] = {
    "#5040": ("value", KEY_HEATSINK_TEMP),
    "#5041": ("value", KEY_CHAMBER_TEMP_PROTOCOL),
    "#5042": ("value", KEY_CHAMBER_TEMP),
    "#5043": ("value", KEY_DRYING_TEMP),
    "#5006": ("value", KEY_RINSE_PRESSURE),
    "#5008": ("value", KEY_LEVEL_PRESSURE),
    "#5009": ("value", KEY_LIQUOR),
    "#5046": ("value", KEY_CONDUCTIVITY_SUMP),
    "#5047": ("value", KEY_CONDUCTIVITY_INLET),
    "#5055": ("value", KEY_VOLTAGE),
    "#5054": ("value", KEY_CURRENT),
    "#5056": ("value", KEY_FREQUENCY),
    "#5060": ("value", KEY_A0),
    "#5076": ("value", KEY_HOLD),
    "#5027": ("value", KEY_MAINT_COUNTER),
    "#5028": ("value", KEY_MAINT_DATE),
    "#5033": ("value", KEY_PROTOCOLS_USED),
    "#5034": ("value", KEY_PROTOCOLS_FREE),
    "#5025": ("info", INFO_YEAR),
    "#5026": ("serial", "serial"),
    "#5035": ("info", INFO_FIRMWARE),
    "#5601": ("info", INFO_FIRMWARE_DATE),
    "#5036": ("info", INFO_PARAMETER),
    "#5602": ("info", INFO_PARAMETER_DATE),
    "#5037": ("info", INFO_UI),
    "#5603": ("info", INFO_UI_DATE),
    "#5038": ("info", INFO_DISPLAY_FW),
}

_AUTOCLAVE_FIELDS: dict[str, _FieldTarget] = {
    "T_279": ("value", KEY_CHAMBER_TEMP),
    "T_281": ("value", KEY_CHAMBER_PRESSURE),
    "T_ValueName_Plateauzeit": ("value", KEY_PLATEAU),
    "T_WinName_Chargen": ("value", KEY_BATCH_TOTAL),
    "T_ValueName_Tagescharge": ("value", KEY_BATCH_DAY),
    "T_Web_ChargenTag": ("value", KEY_BATCH_DAY),
    "T_Web_ChargenGesamt": ("value", KEY_BATCH_TOTAL),
    "T_Web_ChargenErfolgreich": ("value", KEY_BATCH_SUCCESS),
    "T_Web_Wartungsz": ("value", KEY_MAINT_COUNTER),
    "T_Web_Wartungsdatum": ("value", KEY_MAINT_DATE),
    "T_WinName_Seriennummer": ("serial", "serial"),
    "T_ValueName_Baujahr": ("info", INFO_YEAR),
    "T_Web_VersionFirmware": ("info", INFO_FIRMWARE),
    "T_Web_VersionFirmwareDate": ("info", INFO_FIRMWARE_DATE),
    "T_Web_VersionParameter": ("info", INFO_PARAMETER),
    "T_Web_VersionParameterDate": ("info", INFO_PARAMETER_DATE),
    "T_Web_VersionBO": ("info", INFO_UI),
    "T_Web_VersionBoDate": ("info", INFO_UI_DATE),
    "T_Web_ProtBelegt": ("value", KEY_PROTOCOLS_USED),
    "T_Web_ProtFrei": ("value", KEY_PROTOCOLS_FREE),
    "T_Web_LastProgram": ("program", "last"),
    "T_Web_Programmschritte": ("value", KEY_PARTIAL_CYCLE),
    "#5040": ("value", KEY_TEMP_TKP),
    "#5041": ("value", KEY_CHAMBER_TEMP),
    "#5042": ("value", KEY_TEMP_TMA),
    "#5043": ("value", KEY_TEMP_TKW),
    "#5044": ("value", KEY_CHAMBER_PRESSURE_ABS),
    "T_Web_Luftdruck": ("value", KEY_AIR_PRESSURE),
    "T_ValueName_Leitwert": ("value", KEY_CONDUCTIVITY),
    "T_Web_Spuelwert": ("value", KEY_RINSE_VALUE),
    "T_Web_Spuelwert2": ("value", KEY_RINSE_VALUE_2),
    "T_Web_AnzahlSpuelungen": ("value", KEY_RINSE_COUNT),
    "T_Web_Einschaltdauer": ("value", KEY_POWER_ON_HOURS),
    "T_Web_Chargenzeit": ("value", KEY_PROCESS_HOURS),
    "T_Web_Betriebsspannung": ("value", KEY_VOLTAGE),
    "T_Web_Stromaufnahme": ("value", KEY_CURRENT),
}

_FIELD_MAPS = {
    DEVICE_MELATHERM: _MELATHERM_FIELDS,
    DEVICE_AUTOCLAVE: _AUTOCLAVE_FIELDS,
}

_FAULT_IDS = {
    "#5004",
    "#5012",
    "T_InfoHeadSchwereAusnahme",
    "T_Web_NotSterile",
    "T_BoxInfo_ProgLauf_StoerungAbbruch",
}
_ABORT_IDS = {
    "#5011",
    "#5018",
    "T_EventHead_EVT_INF_PROG_ABGEBROCHEN",
    "T_HilfeHead_Win_140_Prog_Abbrechen",
}
_WARNING_IDS = {"#5093", "T_WinName_Warnung"}
_RUNNING_IDS = {"#5063", "#5073", "T_BoxNote_ProgrammLauf"}
_SUCCESS_IDS = {"#5019", "T_EventShort_EVT_INF_PROG_OK"}
_DOOR_IDS = {"#5088", "T_EventHead_EVT_INF_TUERB_OFFEN"}

_SEVERITY = {
    STATE_UNKNOWN: 0,
    STATE_IDLE: 1,
    STATE_FINISHED: 2,
    STATE_DOOR: 3,
    STATE_RUNNING: 4,
    STATE_WARNING: 5,
    STATE_ABORTED: 6,
    STATE_FAULT: 7,
}

_BRANDS = {"MELAtherm", "Vacuklav", "Vacuclav", "Cliniklav", "Euroklav"}
_MBAR_KEYS = {
    KEY_CHAMBER_PRESSURE_ABS,
    KEY_AIR_PRESSURE,
    KEY_RINSE_PRESSURE,
    KEY_LEVEL_PRESSURE,
}
_IGNORED_MARKERS = {"STATUS", "INOUT", "IN+OUT", "VRP", "DOS"}

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")
_NUMBER_RE = re.compile(r"-?\d+(?:[.,]\d+)?")
_DATE_RE = re.compile(r"(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})(?![\d.])")
_ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
_INFO_DATES = {INFO_FIRMWARE_DATE, INFO_PARAMETER_DATE, INFO_UI_DATE}
_TIME_RE = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})\s+(\d{2}):(\d{2})")
_SERIAL_RE = re.compile(r"\b(\d{6}-[A-Z0-9]+)\b", re.IGNORECASE)
_STATE_RE = re.compile(r"<!--\s*STATE:\s*([A-Za-z0-9_+-]+)\s*-->", re.IGNORECASE)
_MELATHERM_MODEL_RE = re.compile(
    r"MELAtherm(?:&nbsp;?|\s)+(\d[0-9A-Za-z.+-]*)", re.IGNORECASE
)
_AUTOCLAVE_MODEL_RE = re.compile(
    r"Vacu[ck]lav(?:&nbsp;?|\s)+(\d[0-9A-Za-z.+-]*)", re.IGNORECASE
)
_INNER_TABLE_RE = re.compile(
    r"<table\b[^>]*>((?:(?!<table\b).)*?)</table>", re.IGNORECASE | re.DOTALL
)
_CELL_RE = re.compile(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", re.IGNORECASE | re.DOTALL)
_FONT_RE = re.compile(r"<font\b[^>]*\bid\s*=\s*[\"']?([^\"'\s>]+)", re.IGNORECASE)
_H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
_WEISS_RE = re.compile(r'class="weiss"[^>]*>(.*?)</td>', re.IGNORECASE | re.DOTALL)
_SCRIPT_RE = re.compile(r"<(script|style)\b[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL)


class NotMelagDevice(Exception):
    """The page is not a MELAG instrument web interface."""


@dataclass(slots=True)
class MelagSnapshot:
    """Normalized reading from one instrument."""

    device_type: str
    model: str
    serial: str | None
    firmware: str | None
    state: str
    program: str | None
    messages: tuple[str, ...]
    warning_code: str | None
    values: dict[str, Any]
    info: dict[str, str]
    unmapped: dict[str, str]
    page_marker: str | None
    device_time: datetime | None

    @property
    def message(self) -> str | None:
        """Single line for the message sensor."""
        if not self.messages:
            return None
        return " · ".join(self.messages)


@dataclass(slots=True)
class _ParseState:
    """Mutable values collected while walking the HTML pages."""

    device_type: str
    model: str | None = None
    serial: str | None = None
    values: dict[str, Any] = field(default_factory=dict)
    info: dict[str, str] = field(default_factory=dict)
    unmapped: dict[str, str] = field(default_factory=dict)
    program: str | None = None
    messages: list[str] = field(default_factory=list)
    partial_cycle: str | None = None
    elapsed: int | None = None
    remaining: int | None = None


def parse_device(
    index_html: str,
    standby_html: str,
    status_html: str,
    inout_html: str | None = None,
) -> MelagSnapshot:
    """Build a snapshot from the pages a MELAG web server exposes."""
    device_type = detect_device(index_html)
    if device_type is None:
        raise NotMelagDevice("Response is not a MELAG web interface")

    parsed = _ParseState(device_type=device_type)
    _apply_index(parsed, index_html)

    if not _is_http_error(status_html):
        _consume_tables(parsed, status_html, program_labels=False)
    if not _is_http_error(standby_html):
        _consume_tables(parsed, standby_html, program_labels=False)
        _consume_banners(parsed, standby_html)
    if inout_html and not _is_http_error(inout_html):
        _consume_tables(parsed, inout_html, program_labels=True)

    state = _resolve_state(standby_html)
    messages = _dedupe(parsed.messages)
    if parsed.program:
        messages = [item for item in messages if item != parsed.program]
    warning_code = _warning_code(messages)

    if state == STATE_RUNNING and parsed.elapsed is not None:
        parsed.values[KEY_ELAPSED] = parsed.elapsed
    if state == STATE_RUNNING and parsed.remaining is not None:
        parsed.values[KEY_REMAINING] = parsed.remaining
    if parsed.partial_cycle:
        parsed.values[KEY_PARTIAL_CYCLE] = parsed.partial_cycle

    firmware = parsed.info.get(INFO_FIRMWARE)
    model = parsed.model or (
        "MELAtherm" if device_type == DEVICE_MELATHERM else "MELAG"
    )
    return MelagSnapshot(
        device_type=device_type,
        model=model,
        serial=parsed.serial,
        firmware=firmware,
        state=state,
        program=parsed.program,
        messages=tuple(messages),
        warning_code=warning_code,
        values=parsed.values,
        info=parsed.info,
        unmapped=parsed.unmapped,
        page_marker=_page_marker(standby_html),
        device_time=(
            _device_time(standby_html)
            or _device_time(status_html)
            or _device_time(index_html)
        ),
    )


def detect_device(html: str) -> str | None:
    """Return the instrument family, or None if this is not a MELAG page."""
    if re.search(r"MELAtherm", html, re.IGNORECASE):
        return DEVICE_MELATHERM
    if re.search(
        r"Vacu[ck]lav|Cliniklav|Euroklav|Premium\s+Autoklav",
        html,
        re.IGNORECASE,
    ):
        return DEVICE_AUTOCLAVE
    if "T_Web_ProgrammLauf" in html or "T_Web_Status" in html:
        return DEVICE_AUTOCLAVE
    if 'id="#5098"' in html or "MELAtherm Webserver" in html:
        return DEVICE_MELATHERM
    return None


def decode_html(payload: bytes) -> str:
    """Decode a device page.

    The pages declare UTF-8. Some instruments still send Windows-1252,
    for example a raw ü in the frame fallback text.
    """
    try:
        return payload.decode("utf-8")
    except UnicodeDecodeError:
        return payload.decode("cp1252")


def normalize(value: str) -> str:
    """Reduce a HTML fragment to a single line of visible text."""
    text = _TAG_RE.sub(" ", value)
    text = text.replace("&nbsp;", " ").replace("&nbsp", " ")
    text = unescape(text).replace("\xa0", " ")
    return _WS_RE.sub(" ", text).strip()


def parse_number(text: str) -> tuple[float | None, str | None]:
    """Parse a measurement. A lone dash means the instrument has no reading."""
    raw = normalize(text)
    if not raw:
        return None, None
    unit = _detect_unit(raw)
    if re.fullmatch(r"-+", raw) or raw.startswith("---"):
        return None, unit
    if re.match(r"^-\s+\D", raw):
        return None, unit
    match = _NUMBER_RE.search(raw)
    if not match:
        return None, unit
    token = match.group(0)
    if "," in token and "." in token:
        if token.rfind(",") > token.rfind("."):
            token = token.replace(".", "").replace(",", ".")
        else:
            token = token.replace(",", "")
    else:
        token = token.replace(",", ".")
    try:
        return float(token), unit
    except ValueError:
        return None, unit


def parse_int(text: str) -> int | None:
    """Parse an integer, including values with leading zeros."""
    number, _unit = parse_number(text)
    if number is None:
        return None
    return int(number)


def parse_date(text: str) -> date | None:
    """Parse a German date such as 01.06.2024, 1.6.2024 or 01.06.24.

    ISO dates (2024-06-01) are accepted as well. Placeholders, impossible
    dates and other text return None.
    """
    raw = normalize(text)
    if not raw:
        return None
    if match := _ISO_DATE_RE.search(raw):
        year, month, day = (int(part) for part in match.groups())
    elif match := _DATE_RE.search(raw):
        day, month = int(match.group(1)), int(match.group(2))
        year = int(match.group(3))
        if len(match.group(3)) == 2:
            year += 2000
    else:
        return None
    if year < 1990:
        return None
    try:
        return date(year, month, day)
    except ValueError:
        return None


def _iso_date_text(text: str) -> str:
    """Return a German date as ISO text, or the text unchanged."""
    parsed = parse_date(text)
    return parsed.isoformat() if parsed else text


def _apply_index(parsed: _ParseState, html: str) -> None:
    """Read model and serial from the start page."""
    if parsed.device_type == DEVICE_MELATHERM:
        match = _MELATHERM_MODEL_RE.search(html)
        if match:
            parsed.model = f"MELAtherm {match.group(1)}"
    else:
        match = _AUTOCLAVE_MODEL_RE.search(html)
        if match:
            brand = (
                "Vacuclav"
                if re.search(r"Vacuclav", match.group(0), re.IGNORECASE)
                else "Vacuklav"
            )
            parsed.model = f"{brand} {match.group(1)}"
    serial = _SERIAL_RE.search(html)
    if serial:
        parsed.serial = serial.group(1)


def _consume_tables(parsed: _ParseState, html: str, *, program_labels: bool) -> None:
    """Store label and value pairs from the tables on one page."""
    field_map = _FIELD_MAPS[parsed.device_type]
    for row_html in _extract_rows(_strip_ignored(html)):
        cells = _parse_cells(row_html)
        index = 0
        while index < len(cells):
            text, font_ids = cells[index]
            nxt = cells[index + 1] if index + 1 < len(cells) else None
            if nxt and _is_phase_countdown(text):
                minutes = parse_int(nxt[0])
                if minutes is not None:
                    parsed.remaining = minutes
                index += 2
                continue
            if font_ids and nxt and not nxt[1]:
                target = _lookup_field(field_map, font_ids)
                if target is not None:
                    _store_target(parsed, target, nxt[0])
                elif nxt[0]:
                    parsed.unmapped[font_ids[0]] = nxt[0]
                index += 2
                continue
            if nxt and not font_ids and text in _BRANDS and not nxt[1]:
                parsed.model = f"{text} {nxt[0]}".strip()
                index += 2
                continue
            if program_labels and not font_ids and nxt and not nxt[1]:
                kind = _program_label(text)
                if kind == "program" and nxt[0] and not _is_status_text(nxt[0]):
                    parsed.program = parsed.program or nxt[0]
                    index += 2
                    continue
                if kind == "partial":
                    parsed.partial_cycle = _plain_text(nxt[0])
                    index += 2
                    continue
                if kind == "remaining":
                    parsed.remaining = parse_int(nxt[0])
                    index += 2
                    continue
            index += 1


def _consume_banners(parsed: _ParseState, html: str) -> None:
    """Read the program name and status lines from the display area."""
    for chunk in _H1_RE.findall(html):
        text = normalize(chunk)
        if not text:
            continue
        if _looks_like_program(text):
            parsed.program = parsed.program or text
            continue
        clock = _clock_minutes(text)
        if clock is not None:
            elapsed, remaining = clock
            if elapsed is not None:
                parsed.elapsed = elapsed
            if remaining is not None:
                parsed.remaining = remaining
            continue
        parsed.messages.append(text)
    display_program_seen = False
    for chunk in _WEISS_RE.findall(html):
        text = normalize(chunk)
        if not text:
            continue
        if _is_status_text(text):
            elapsed = _elapsed_minutes(text)
            if elapsed is not None:
                parsed.elapsed = elapsed
            parsed.messages.append(text)
            continue
        # The first plain line in the blue display is the program name,
        # including names such as "Vakuumtest" that do not contain "Programm".
        if not display_program_seen:
            parsed.program = text
            display_program_seen = True
            continue
        parsed.messages.append(text)


def _store_target(parsed: _ParseState, target: _FieldTarget, raw: str) -> None:
    """Write one table cell into the snapshot bucket selected by its font id."""
    kind, name = target
    if kind == "serial":
        serial = _plain_text(raw)
        if serial:
            parsed.serial = serial
        return
    if kind == "program":
        program = _plain_text(raw)
        if program and not _is_status_text(program):
            parsed.program = parsed.program or program
        return
    if kind == "info":
        if name == INFO_FIRMWARE:
            firmware = _plain_text(raw)
            if firmware:
                parsed.info[INFO_FIRMWARE] = firmware
            return
        text = _plain_text(raw)
        if text:
            parsed.info[name] = _iso_date_text(text) if name in _INFO_DATES else text
        return
    _store_value(parsed.values, name, raw)


def _store_value(values: dict[str, Any], key: str, raw: str) -> None:
    """Parse one measurement into the unit the sensor expects."""
    kind = FIELD_KINDS[key]
    if kind == _KIND_INT:
        parsed = parse_int(raw)
        if parsed is not None:
            values[key] = parsed
        return
    if kind == _KIND_DATE:
        parsed_date = parse_date(raw)
        if parsed_date is not None:
            values[key] = parsed_date
        return
    if kind == _KIND_TEXT:
        text = _plain_text(raw)
        if text:
            values[key] = text
        return
    number, unit = parse_number(raw)
    if number is None:
        values.setdefault(key, None)
        return
    if key == KEY_CURRENT and unit == "mA":
        number = number / 1000
    elif key == KEY_CHAMBER_PRESSURE and unit == "mbar":
        number = number / 1000
    elif key in _MBAR_KEYS and unit == "bar":
        number = number * 1000
    values[key] = number


def _lookup_field(
    field_map: dict[str, _FieldTarget],
    font_ids: tuple[str, ...],
) -> _FieldTarget | None:
    """Resolve a font id, including MELAtherm cells that contain two ids."""
    id_set = set(font_ids)
    if "#5030" in id_set:
        return ("value", KEY_BATCH_DAY)
    if "#5032" in id_set or "#5606" in id_set:
        return ("value", KEY_BATCH_SUCCESS)
    if "#5031" in id_set or "#5605" in id_set:
        return ("value", KEY_BATCH_TOTAL)
    for font_id in font_ids:
        if font_id in field_map:
            return field_map[font_id]
    return None


def _resolve_state(standby_html: str) -> str:
    """Pick the most severe state found on the program page."""
    if _is_http_error(standby_html):
        return STATE_UNKNOWN
    font_ids = set(_FONT_RE.findall(standby_html))
    marker_state = _state_from_marker(_page_marker(standby_html))
    state = marker_state or STATE_UNKNOWN
    content_state = _state_from_ids(font_ids)
    banner_state = _state_from_banners(standby_html)
    for candidate in (content_state, banner_state):
        if not candidate:
            continue
        # The end marker is authoritative over leftover running text.
        if marker_state == STATE_FINISHED and candidate == STATE_RUNNING:
            continue
        if _SEVERITY[candidate] > _SEVERITY[state]:
            state = candidate
    if state == STATE_UNKNOWN:
        return STATE_IDLE
    return state


def _state_from_ids(font_ids: set[str]) -> str | None:
    """Map known font ids to a device state."""
    if font_ids & _FAULT_IDS:
        return STATE_FAULT
    if font_ids & _ABORT_IDS:
        return STATE_ABORTED
    if font_ids & _WARNING_IDS:
        return STATE_WARNING
    if font_ids & _RUNNING_IDS:
        return STATE_RUNNING
    if font_ids & _DOOR_IDS:
        return STATE_DOOR
    if font_ids & _SUCCESS_IDS:
        return STATE_FINISHED
    return None


def _state_from_banners(html: str) -> str | None:
    """Map heading and display text to a device state."""
    chunks = [normalize(chunk) for chunk in _H1_RE.findall(html)]
    chunks.extend(normalize(chunk) for chunk in _WEISS_RE.findall(html))
    found: str | None = None
    for text in chunks:
        candidate = _state_from_text(text)
        if candidate and (found is None or _SEVERITY[candidate] > _SEVERITY[found]):
            found = candidate
    return found


def _state_from_text(text: str) -> str | None:
    """Map one visible sentence to a device state."""
    folded = text.casefold()
    if any(
        token in folded
        for token in (
            "nicht steril",
            "not sterile",
            "non stérile",
            "störung",
            "malfunction",
        )
    ):
        return STATE_FAULT
    if any(token in folded for token in ("abgebrochen", "abbruch", "cancel")):
        return STATE_ABORTED
    if any(token in folded for token in ("warnung", "warning", "warnhinweis")):
        return STATE_WARNING
    if any(
        token in folded
        for token in ("programm läuft", "program running", "programme en cours")
    ):
        return STATE_RUNNING
    if any(token in folded for token in ("tür offen", "door open", "tür entriegelt")):
        return STATE_DOOR
    if any(token in folded for token in ("erfolgreich", "successfully", "réussi")):
        return STATE_FINISHED
    return None


def _state_from_marker(marker: str | None) -> str | None:
    """Map the HTML comment STATE marker to a device state."""
    if not marker:
        return None
    key = marker.upper()
    if key in _IGNORED_MARKERS:
        return None
    if "FAULT" in key or "ERROR" in key or "STOER" in key or "STOR" in key:
        return STATE_FAULT
    if "WARN" in key:
        return STATE_WARNING
    if "ABORT" in key or "CANCEL" in key:
        return STATE_ABORTED
    if any(token in key for token in ("RUN", "ACTIVE", "CYCLE")):
        return STATE_RUNNING
    if "DOOR" in key:
        return STATE_DOOR
    if any(token in key for token in ("SUCCESS", "FINISH", "DONE", "ENDE")):
        return STATE_FINISHED
    if key in {"END", "OK"} or key.endswith(("_END", "_OK")):
        return STATE_FINISHED
    if any(token in key for token in ("STANDBY", "IDLE", "READY")):
        return STATE_IDLE
    if "PROG" in key:
        return STATE_RUNNING
    return None


def _page_marker(html: str) -> str | None:
    """Return the STATE comment from a page, if the device sent one."""
    match = _STATE_RE.search(html)
    if not match:
        return None
    return match.group(1)


def _device_time(html: str) -> datetime | None:
    """Return the clock printed on the page, without a timezone."""
    text = html.replace("&nbsp;", " ").replace("&nbsp", " ")
    match = _TIME_RE.search(text)
    if not match:
        return None
    day, month, year, hour, minute = (int(part) for part in match.groups())
    try:
        return datetime(year, month, day, hour, minute)
    except ValueError:
        return None


def _warning_code(messages: list[str]) -> str | None:
    """Return a code such as W100 from the status text."""
    blob = " ".join(messages)
    match = re.search(r"\bW\s?(\d{2,4})\b", blob, re.IGNORECASE)
    if match:
        return f"W{match.group(1)}"
    match = re.search(
        r"\b(?:Warnung|Warning|Störung|Fehler)\s*(\d{2,4})\b",
        blob,
        re.IGNORECASE,
    )
    if match:
        return f"W{match.group(1)}"
    return None


def _program_label(label: str) -> str | None:
    """Classify a bilingual MELAtherm label as program, partial cycle, or time."""
    folded = label.casefold().strip(" :")
    if folded.startswith("teilzyklus") or "partial cycle" in folded:
        return "partial"
    if folded.startswith("programm / program") or folded in {"programm", "program"}:
        return "program"
    if folded.startswith("noch / still") or folded in {"noch", "still"}:
        return "remaining"
    return None


def _is_phase_countdown(label: str) -> bool:
    """True for a 'Zeit bis …ende' row, such as drying or sterilization."""
    folded = label.casefold().strip(" :")
    return folded.startswith("zeit bis ") and "ende" in folded


def _elapsed_minutes(text: str) -> int | None:
    """Minutes already run from a display line like 'Programm läuft 12 Min.'."""
    folded = text.casefold()
    if not any(
        token in folded
        for token in ("programm läuft", "program running", "programme en cours")
    ):
        return None
    match = re.search(r"(\d+)\s*min", folded)
    if match is None:
        return None
    return int(match.group(1))


def _clock_minutes(text: str) -> tuple[int | None, int | None] | None:
    """Return elapsed and remaining minutes from a 'läuft seit … noch …' line."""
    folded = text.casefold()
    if "läuft seit" not in folded and "running since" not in folded:
        return None
    elapsed_match = re.search(r"(?:läuft seit|running since)\s+(\d+)", folded)
    remaining_match = re.search(r"(?:noch|still)\s+(\d+)", folded)
    elapsed = int(elapsed_match.group(1)) if elapsed_match else None
    remaining = int(remaining_match.group(1)) if remaining_match else None
    return elapsed, remaining


def _looks_like_program(text: str) -> bool:
    """Return True when a line names a program rather than a status."""
    if _is_status_text(text):
        return False
    folded = text.casefold()
    return "programm" in folded or folded.endswith(" program") or "program " in folded


def _is_status_text(text: str) -> bool:
    """Return True when the line describes the device state."""
    return _state_from_text(text) is not None


def _plain_text(value: str) -> str | None:
    """Return visible text, or None for the device's empty placeholders."""
    cleaned = normalize(value)
    if not cleaned or cleaned.startswith("---") or cleaned in {"-", "--", "----"}:
        return None
    return cleaned


def _detect_unit(raw: str) -> str | None:
    """Return the unit suffix printed next to a number."""
    folded = raw.casefold().replace("µ", "u").replace("μ", "u")
    if "°" in raw or "degc" in folded:
        return "°C"
    if "usl/cm" in folded or "us/cm" in folded:
        return "µS/cm"
    if "mbar" in folded:
        return "mbar"
    if re.search(r"\bbar\b", folded):
        return "bar"
    if re.search(r"\bma\b", folded):
        return "mA"
    if re.search(r"\ba\b", folded):
        return "A"
    if re.search(r"\bv\b", folded):
        return "V"
    if "hz" in folded:
        return "Hz"
    if re.search(r"\bh\b", folded):
        return "h"
    if "min" in folded:
        return "min"
    return None


def _extract_rows(html: str) -> list[str]:
    """Return table rows, innermost tables first.

    Vacuklav status pages nest the data tables inside a layout table. A single
    regular expression would stop at the first closing tag and drop a row.
    """
    rows: list[str] = []
    working = html
    for _ in range(20):
        found = False

        def _replace(match: re.Match[str]) -> str:
            """Collect rows from one innermost table and remove it."""
            nonlocal found
            found = True
            rows.extend(_rows_in(match.group(1)))
            return " "

        updated = _INNER_TABLE_RE.sub(_replace, working)
        if not found:
            break
        working = updated
    rows.extend(_rows_in(working))
    return rows


def _rows_in(fragment: str) -> list[str]:
    """Split rows on each opening tr.

    MELAtherm status pages leave the header row unclosed, so a search for
    the next </tr> would swallow the following data row.
    """
    starts = [match.start() for match in re.finditer(r"<tr\b", fragment, re.IGNORECASE)]
    rows: list[str] = []
    for index, start in enumerate(starts):
        end_limit = starts[index + 1] if index + 1 < len(starts) else len(fragment)
        close = re.search(r"</tr\s*>", fragment[start:end_limit], re.IGNORECASE)
        if close:
            rows.append(fragment[start : start + close.end()])
        else:
            rows.append(fragment[start:end_limit])
    return rows


def _parse_cells(row_html: str) -> list[tuple[str, tuple[str, ...]]]:
    """Return the visible text and font ids of each cell."""
    cells: list[tuple[str, tuple[str, ...]]] = []
    for cell in _CELL_RE.findall(row_html):
        cells.append((normalize(cell), tuple(_FONT_RE.findall(cell))))
    return cells


def _strip_ignored(html: str) -> str:
    """Remove scripts, styles, and comments before reading tables."""
    without_code = _SCRIPT_RE.sub(" ", html)
    return re.sub(r"<!--.*?-->", " ", without_code, flags=re.DOTALL)


def _is_http_error(html: str) -> bool:
    """Return True for the device's own file-not-found page."""
    return "HTTP Error" in html and "File not found" in html


def _dedupe(items: list[str]) -> list[str]:
    """Drop empty and repeated messages while keeping the first occurrence."""
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result
