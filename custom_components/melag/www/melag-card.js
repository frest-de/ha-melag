const TEXT = {
  de: {
    missing: "Einen Sensor des Geräts wählen.",
    appearance: "Aussehen",
    content: "Inhalt",
    interactions: "Aktionen",
    entity: "Entität",
    name: "Name",
    icon: "Icon",
    iconHelp: "Leer lassen für das Symbol.",
    iconColor: "Farbe",
    layout: "Ausrichtung",
    horizontal: "Nebeneinander",
    vertical: "Untereinander",
    primary: "Erste Zeile",
    secondary: "Zweite Zeile",
    multiline: "Zweite Zeile mehrzeilig",
    metrics: "Messwerte",
    showIcon: "Symbol anzeigen",
    showProgress: "Fortschrittsbalken",
    showPercent: "Prozentzahl",
    showEta: "Fertigstellungszeit",
    etaHelp: "Uhrzeit, zu der die aktuelle Restzeit abläuft.",
    showBadge: "Hinweis am Symbol",
    primaryName: "Name",
    colorState: "Nach Status",
    colorPrimary: "Akzentfarbe",
    tap: "Tippen",
    hold: "Halten",
    doubleTap: "Doppeltippen",
    remaining: (value) => `noch ${value}`,
    elapsed: (value) => `seit ${value}`,
    etaLabel: "Fertig",
    unavailable: "Nicht verfügbar",
  },
  en: {
    missing: "Pick a sensor of the device.",
    appearance: "Appearance",
    content: "Content",
    interactions: "Actions",
    entity: "Entity",
    name: "Name",
    icon: "Icon",
    iconHelp: "Leave empty to use the symbol.",
    iconColor: "Color",
    layout: "Layout",
    horizontal: "Horizontal",
    vertical: "Vertical",
    primary: "Primary line",
    secondary: "Secondary line",
    multiline: "Multiline secondary",
    metrics: "Readings",
    showIcon: "Show icon",
    showProgress: "Progress bar",
    showPercent: "Percentage",
    showEta: "Finish time",
    etaHelp: "Clock time when the current remaining time runs out.",
    showBadge: "Badge on the icon",
    primaryName: "Name",
    colorState: "From status",
    colorPrimary: "Accent color",
    tap: "Tap",
    hold: "Hold",
    doubleTap: "Double tap",
    remaining: (value) => `${value} left`,
    elapsed: (value) => `${value} elapsed`,
    etaLabel: "Done",
    unavailable: "Unavailable",
  },
};

const FIELDS = {
  de: {
    status: "Status",
    program: "Programm",
    message: "Meldung",
    partial_cycle: "Teilzyklus",
    remaining_minutes: "Restzeit",
    elapsed_minutes: "Laufzeit",
    hold_time: "Haltezeit",
    eta: "Fertigstellungszeit",
    percent: "Prozent",
    warning_code: "Warncode",
    batch_day: "Tagescharge",
    batch_total: "Gesamtchargen",
    batch_success: "Erfolgreiche Chargen",
    maintenance_counter: "Wartungszähler",
    maintenance_date: "Wartungsdatum",
    chamber_temperature: "Kammertemperatur",
    chamber_pressure: "Kammerdruck",
    conductivity: "Leitwert",
    a0: "A0-Wert",
    conductivity_sump: "Leitwert Pumpensumpf",
    chamber_temperature_protocol: "Kammertemperatur Protokoll",
    heatsink_temperature: "Kühlkörpertemperatur",
    drying_temperature: "Trocknungstemperatur",
    rinse_pressure: "Spüldruck",
    level_pressure: "Kammer-Niveaudruck",
    conductivity_inlet: "Leitwert Wasserzulauf",
    liquor_amount: "Flottenmenge",
    temperature_tkp: "Temperatur TKP",
    temperature_tma: "Temperatur TMA",
    temperature_tkw: "Temperatur TKW",
    chamber_pressure_absolute: "Kammerdruck absolut",
    air_pressure: "Luftdruck",
    rinse_value: "Spülwert",
    rinse_value_2: "Spülwert 2",
    rinse_count: "Spülvorgänge",
    power_on_hours: "Einschaltdauer",
    process_hours: "Prozesszeit",
    plateau_time: "Plateauzeit",
    voltage: "Betriebsspannung",
    current: "Stromaufnahme",
    frequency: "Netzfrequenz",
    protocols_used: "Protokollspeicher",
    protocols_free: "Protokollspeicher frei",
  },
  en: {
    status: "Status",
    program: "Program",
    message: "Message",
    partial_cycle: "Partial cycle",
    remaining_minutes: "Time remaining",
    elapsed_minutes: "Elapsed time",
    hold_time: "Hold time",
    eta: "Finish time",
    percent: "Percent",
    warning_code: "Warning code",
    batch_day: "Batch today",
    batch_total: "Batches total",
    batch_success: "Successful batches",
    maintenance_counter: "Maintenance counter",
    maintenance_date: "Maintenance date",
    chamber_temperature: "Chamber temperature",
    chamber_pressure: "Chamber pressure",
    conductivity: "Conductivity",
    a0: "A0 value",
    conductivity_sump: "Sump conductivity",
    chamber_temperature_protocol: "Protocol chamber temperature",
    heatsink_temperature: "Heatsink temperature",
    drying_temperature: "Drying temperature",
    rinse_pressure: "Rinse pressure",
    level_pressure: "Level pressure",
    conductivity_inlet: "Inlet conductivity",
    liquor_amount: "Liquor amount",
    temperature_tkp: "Temperature TKP",
    temperature_tma: "Temperature TMA",
    temperature_tkw: "Temperature TKW",
    chamber_pressure_absolute: "Absolute chamber pressure",
    air_pressure: "Air pressure",
    rinse_value: "Rinse value",
    rinse_value_2: "Rinse value 2",
    rinse_count: "Rinse count",
    power_on_hours: "Power-on time",
    process_hours: "Process time",
    plateau_time: "Plateau time",
    voltage: "Supply voltage",
    current: "Current",
    frequency: "Mains frequency",
    protocols_used: "Stored protocols",
    protocols_free: "Free protocol memory",
  },
};

const SECONDARY_FIELDS = [
  "status",
  "program",
  "message",
  "partial_cycle",
  "remaining_minutes",
  "elapsed_minutes",
  "hold_time",
  "eta",
  "percent",
  "warning_code",
  "batch_day",
  "batch_total",
];

const METRIC_FIELDS = Object.keys(FIELDS.de).filter(
  (key) => key !== "eta" && key !== "percent",
);

const COLORS = {
  red: "244, 67, 54",
  pink: "233, 30, 99",
  purple: "156, 39, 176",
  "deep-purple": "103, 58, 183",
  indigo: "63, 81, 181",
  blue: "33, 150, 243",
  "light-blue": "3, 169, 244",
  cyan: "0, 188, 212",
  teal: "0, 150, 136",
  green: "76, 175, 80",
  "light-green": "139, 195, 74",
  lime: "205, 220, 57",
  yellow: "255, 235, 59",
  amber: "255, 193, 7",
  orange: "255, 152, 0",
  "deep-orange": "255, 87, 34",
  brown: "121, 85, 72",
  grey: "158, 158, 158",
  "blue-grey": "96, 125, 139",
  black: "0, 0, 0",
  white: "255, 255, 255",
  disabled: "189, 189, 189",
};

const STATE_COLOR = {
  idle: "green",
  running: "blue",
  finished: "green",
  warning: "amber",
  fault: "red",
  aborted: "deep-orange",
  door_open: "amber",
  unknown: "disabled",
  unavailable: "disabled",
};

const COLOR_LABELS = {
  de: {
    red: "Rot",
    pink: "Pink",
    purple: "Violett",
    "deep-purple": "Dunkles Violett",
    indigo: "Indigo",
    blue: "Blau",
    "light-blue": "Hellblau",
    cyan: "Cyan",
    teal: "Türkis",
    green: "Grün",
    "light-green": "Hellgrün",
    lime: "Lindgrün",
    yellow: "Gelb",
    amber: "Bernstein",
    orange: "Orange",
    "deep-orange": "Dunkles Orange",
    brown: "Braun",
    grey: "Grau",
    "blue-grey": "Blaugrau",
    black: "Schwarz",
    white: "Weiß",
    disabled: "Deaktiviert",
  },
  en: {
    red: "Red",
    pink: "Pink",
    purple: "Purple",
    "deep-purple": "Deep purple",
    indigo: "Indigo",
    blue: "Blue",
    "light-blue": "Light blue",
    cyan: "Cyan",
    teal: "Teal",
    green: "Green",
    "light-green": "Light green",
    lime: "Lime",
    yellow: "Yellow",
    amber: "Amber",
    orange: "Orange",
    "deep-orange": "Deep orange",
    brown: "Brown",
    grey: "Grey",
    "blue-grey": "Blue grey",
    black: "Black",
    white: "White",
    disabled: "Disabled",
  },
};

function language(hass) {
  const code = hass?.locale?.language || hass?.language || "en";
  return code.startsWith("de") ? "de" : "en";
}

function textOf(hass) {
  return TEXT[language(hass)];
}

function defaults(variant) {
  if (variant === "progress") {
    return {
      layout: "horizontal",
      primary: "name",
      secondary: ["program", "partial_cycle", "remaining_minutes"],
      metrics: [],
      show_icon: true,
      show_progress: true,
      show_percent: true,
      show_eta: true,
      show_badge: true,
      icon_color: "state",
      multiline_secondary: false,
    };
  }
  return {
    layout: "horizontal",
    primary: "name",
    secondary: ["status"],
    metrics: ["chamber_temperature", "chamber_pressure", "batch_day"],
    show_icon: true,
    show_progress: false,
    show_percent: true,
    show_eta: false,
    show_badge: true,
    icon_color: "state",
    multiline_secondary: false,
  };
}

function asList(value) {
  if (Array.isArray(value)) {
    return value.filter((item) => typeof item === "string" && item);
  }
  if (typeof value === "string" && value) {
    return [value];
  }
  return [];
}

function merged(variant, config) {
  const result = { ...defaults(variant), ...(config || {}) };
  result.secondary = asList(
    config && Object.prototype.hasOwnProperty.call(config, "secondary")
      ? config.secondary
      : result.secondary,
  );
  result.metrics = asList(
    config && Object.prototype.hasOwnProperty.call(config, "metrics")
      ? config.metrics
      : result.metrics,
  );
  return result;
}

function registryEntry(hass, entityId) {
  return hass?.entities?.[entityId];
}

function siblings(hass, entityId) {
  const deviceId = registryEntry(hass, entityId)?.device_id;
  const byKey = {};
  if (!deviceId || !hass.entities) {
    return byKey;
  }
  for (const [id, info] of Object.entries(hass.entities)) {
    if (info.device_id === deviceId && info.translation_key) {
      byKey[info.translation_key] = id;
    }
  }
  return byKey;
}

function reading(hass, entityId) {
  if (!entityId) {
    return null;
  }
  const state = hass.states[entityId];
  if (!state || state.state === "unknown" || state.state === "unavailable") {
    return null;
  }
  return state;
}

function formatState(hass, state) {
  if (!state) {
    return "";
  }
  if (typeof hass.formatEntityState === "function") {
    try {
      return hass.formatEntityState(state);
    } catch (_err) {
      return state.state;
    }
  }
  return state.state;
}

function quantity(hass, state) {
  if (!state) {
    return "";
  }
  if (typeof hass?.formatEntityState === "function") {
    try {
      return hass.formatEntityState(state);
    } catch (_err) {
      // Fall back to the local formatting below.
    }
  }
  const lang = hass?.locale?.language || hass?.language || "de";
  const unit = state.attributes.unit_of_measurement;
  if (state.attributes.device_class === "date") {
    const [year, month, day] = state.state.split("-").map(Number);
    if (year && month && day) {
      return new Intl.DateTimeFormat(lang, { dateStyle: "medium" }).format(
        new Date(year, month - 1, day),
      );
    }
  }
  const number = Number(state.state);
  if (state.state !== "" && Number.isFinite(number)) {
    const precision = registryEntry(hass, state.entity_id)?.display_precision;
    const options = Number.isInteger(precision)
      ? { minimumFractionDigits: precision, maximumFractionDigits: precision }
      : { maximumFractionDigits: 2 };
    const text = new Intl.NumberFormat(lang, options).format(number);
    return unit ? `${text} ${unit}` : text;
  }
  return unit ? `${state.state} ${unit}` : state.state;
}

function percentOf(state) {
  if (!state) {
    return null;
  }
  const value = Number(state.state);
  if (!Number.isFinite(value)) {
    return null;
  }
  return Math.max(0, Math.min(100, value));
}

function estimateRemaining(remainingState, elapsedState, percent) {
  if (remainingState) {
    const value = Number(remainingState.state);
    if (Number.isFinite(value)) {
      return value;
    }
  }
  if (elapsedState && percent !== null && percent > 0 && percent < 100) {
    const elapsed = Number(elapsedState.state);
    if (Number.isFinite(elapsed)) {
      return (elapsed * (100 - percent)) / percent;
    }
  }
  return null;
}

function clock(hass, date) {
  const format = hass?.locale?.time_format;
  const hour12 = format === "12" ? true : format === "24" ? false : undefined;
  const lang = hass?.locale?.language || hass?.language || "de";
  return new Intl.DateTimeFormat(lang, {
    hour: "2-digit",
    minute: "2-digit",
    hour12,
  }).format(date);
}

function anchoredEta(store, entityId, remaining) {
  const rounded = Math.round(remaining);
  if (!Number.isFinite(rounded) || rounded <= 0) {
    delete store[entityId];
    return null;
  }
  const previous = store[entityId];
  if (previous && previous.remaining === rounded) {
    return new Date(previous.eta);
  }
  const eta = Date.now() + rounded * 60000;
  store[entityId] = { remaining: rounded, eta };
  return new Date(eta);
}

function rgbFor(colorName, status) {
  let name = colorName || "state";
  if (name === "state") {
    name = STATE_COLOR[status] || "blue";
  }
  if (name === "primary") {
    return "var(--rgb-primary-color)";
  }
  return COLORS[name] || "var(--rgb-primary-color)";
}

function iconFor(key, state) {
  if (state?.attributes?.icon) {
    return state.attributes.icon;
  }
  if (key.includes("temperature") || key.startsWith("temperature_")) {
    return "mdi:thermometer";
  }
  if (key.includes("pressure")) {
    return "mdi:gauge";
  }
  if (key.includes("conduct")) {
    return "mdi:water-check";
  }
  if (key.includes("batch") || key.includes("protocol")) {
    return "mdi:counter";
  }
  if (
    key.includes("hour") ||
    key.includes("time") ||
    key.includes("minutes") ||
    key === "plateau_time"
  ) {
    return "mdi:timer-outline";
  }
  if (key === "voltage" || key === "frequency") {
    return "mdi:sine-wave";
  }
  if (key === "current") {
    return "mdi:current-dc";
  }
  return "mdi:information-outline";
}

function symbol() {
  const holder = document.createElement("template");
  holder.innerHTML = `
    <svg viewBox="0 0 64 64" aria-hidden="true">
      <g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round">
        <path d="M21.5 23.2C21.5 17.6 27.2 17.6 27.2 23.2"/>
        <path d="M29.2 22C29.2 15.2 34.8 15.2 34.8 22"/>
        <path d="M36.8 23.2C36.8 17.6 42.5 17.6 42.5 23.2"/>
        <rect x="16.5" y="28.5" width="31" height="21" rx="6.5"/>
        <circle cx="32" cy="39" r="5"/>
      </g>
    </svg>
  `;
  return holder.content.firstElementChild;
}

function fieldText(field, ctx) {
  switch (field) {
    case "status":
      return ctx.statusText;
    case "program":
      return ctx.program;
    case "message":
      return ctx.message;
    case "partial_cycle":
      return ctx.step;
    case "remaining_minutes":
      return ctx.remainingText;
    case "elapsed_minutes":
      return ctx.elapsedText;
    case "hold_time":
      return ctx.holdText;
    case "eta":
      return ctx.etaText;
    case "percent":
      return ctx.percentText;
    case "warning_code":
      return ctx.warning;
    case "batch_day":
      return ctx.batchDay;
    case "batch_total":
      return ctx.batchTotal;
    default:
      return "";
  }
}

function actionOf(config, key, fallback) {
  return config[key] || { action: fallback };
}

function fireAction(host, config, action) {
  host.dispatchEvent(
    new CustomEvent("hass-action", {
      bubbles: true,
      composed: true,
      detail: {
        config: {
          ...config,
          tap_action: actionOf(config, "tap_action", "more-info"),
          hold_action: actionOf(config, "hold_action", "none"),
          double_tap_action: actionOf(config, "double_tap_action", "none"),
        },
        action,
      },
    }),
  );
}

function bindActions(card, host, config) {
  let held = false;
  let timer = null;
  let clickTimer = null;
  const clear = () => clearTimeout(timer);
  card.addEventListener("pointerdown", (event) => {
    if (event.button !== undefined && event.button !== 0) {
      return;
    }
    held = false;
    timer = setTimeout(() => {
      held = true;
      fireAction(host, config, "hold");
    }, 500);
  });
  card.addEventListener("pointerup", clear);
  card.addEventListener("pointercancel", clear);
  card.addEventListener("pointerleave", clear);
  card.addEventListener("click", (event) => {
    event.preventDefault();
    if (held) {
      held = false;
      return;
    }
    if (clickTimer) {
      clearTimeout(clickTimer);
      clickTimer = null;
      fireAction(host, config, "double_tap");
      return;
    }
    clickTimer = setTimeout(() => {
      clickTimer = null;
      fireAction(host, config, "tap");
    }, 220);
  });
  card.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " ") {
      return;
    }
    event.preventDefault();
    fireAction(host, config, "tap");
  });
}

function findStatus(hass) {
  return Object.keys(hass?.states || {}).find((id) => {
    const info = registryEntry(hass, id);
    return info?.platform === "melag" && info?.translation_key === "status";
  });
}

const CARD_STYLE = `
  :host { display: block; height: 100%; }
  ha-card {
    height: 100%;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  ha-card.action { cursor: pointer; }
  .container {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 12px;
    padding: 12px;
    min-width: 0;
  }
  .has-extra .container { padding-bottom: 4px; }
  .container.vertical {
    flex-direction: column;
    justify-content: center;
    text-align: center;
  }
  .shape {
    position: relative;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
    background: rgba(var(--melag-rgb), 0.2);
    color: rgb(var(--melag-rgb));
  }
  .shape ha-icon {
    --mdc-icon-size: 20px;
    color: rgb(var(--melag-rgb));
  }
  .shape svg { width: 22px; height: 22px; display: block; }
  .badge {
    position: absolute;
    top: -2px;
    right: -2px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: rgb(var(--melag-badge));
    box-shadow: 0 0 0 2px var(--card-background-color, var(--ha-card-background));
  }
  .info {
    min-width: 0;
    flex: 1;
    display: flex;
    flex-direction: column;
  }
  .vertical .info { align-items: center; width: 100%; }
  .primary, .secondary, .eta-time, .eta-label, .pct, .chip {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .primary {
    font-size: 14px;
    font-weight: 700;
    line-height: 20px;
    color: var(--primary-text-color);
  }
  .secondary {
    font-size: 12px;
    font-weight: 500;
    line-height: 16px;
    color: var(--secondary-text-color);
  }
  .secondary.multi { white-space: normal; }
  .eta { margin-left: auto; text-align: end; flex: 0 0 auto; }
  .vertical .eta { margin-left: 0; text-align: center; }
  .eta-time {
    font-size: 14px;
    font-weight: 700;
    line-height: 20px;
    color: var(--primary-text-color);
  }
  .eta-label {
    font-size: 12px;
    font-weight: 500;
    line-height: 16px;
    color: var(--secondary-text-color);
  }
  .bar-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0 12px 12px 60px;
    min-width: 0;
  }
  .bar-row.vertical,
  .bar-row.no-icon { margin-left: 12px; }
  .track {
    position: relative;
    flex: 1 1 auto;
    min-width: 0;
    height: 6px;
    border-radius: 999px;
    background: rgba(var(--melag-rgb), 0.24);
    overflow: hidden;
  }
  .fill {
    height: 100%;
    width: 0;
    border-radius: inherit;
    background: rgb(var(--melag-rgb));
  }
  .fill.busy {
    width: 100%;
    animation: melag-pulse 1.4s ease-in-out infinite;
  }
  .pct {
    flex: 0 0 auto;
    font-size: 12px;
    font-weight: 700;
    line-height: 16px;
    color: var(--secondary-text-color);
  }
  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 0 12px 12px;
  }
  .chips.vertical { justify-content: center; }
  .chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    max-width: 100%;
    height: 32px;
    padding: 0 10px 0 6px;
    border-radius: 16px;
    background: rgba(var(--rgb-primary-text-color, 0, 0, 0), 0.05);
    color: var(--primary-text-color);
    font-size: 12px;
    font-weight: 700;
    line-height: 16px;
  }
  .chip ha-icon {
    --mdc-icon-size: 16px;
    color: rgb(var(--melag-rgb));
    flex: 0 0 auto;
  }
  @keyframes melag-pulse {
    0%, 100% { opacity: 0.35; }
    50% { opacity: 1; }
  }
`;

class MelagCard extends HTMLElement {
  constructor() {
    super();
    this._variant = "device";
    this._eta = {};
    this.attachShadow({ mode: "open" });
  }

  static getConfigElement() {
    return document.createElement("melag-device-card-editor");
  }

  static getStubConfig(hass) {
    const entity = findStatus(hass);
    return { ...(entity ? { entity } : {}), ...defaults("device") };
  }

  getGridOptions() {
    const config = merged(this._variant, this._config || {});
    let rows = 1;
    if (config.show_progress) {
      rows += 1;
    }
    if ((config.metrics || []).length) {
      rows += 1;
    }
    return { columns: 6, min_columns: 3, rows };
  }

  setConfig(config) {
    if (!config || !config.entity) {
      throw new Error("A status entity is required");
    }
    this._config = config;
  }

  set hass(hass) {
    this._hass = hass;
    if (this._config) {
      this._render();
    }
  }

  _render() {
    const hass = this._hass;
    const config = merged(this._variant, this._config);
    const text = textOf(hass);
    const root = config.entity;
    const state = hass.states[root];
    const keys = siblings(hass, root);
    const statusState = hass.states[keys.status || root];
    const statusKey = statusState?.state || "unknown";
    const program = reading(hass, keys.program);
    const message = reading(hass, keys.message);
    const progressState = reading(hass, keys.program_progress);
    const progress = percentOf(progressState);
    const running = reading(hass, keys.running)?.state === "on" || statusKey === "running";
    const remaining = reading(hass, keys.remaining_minutes);
    const elapsed = reading(hass, keys.elapsed_minutes);
    const hold = reading(hass, keys.hold_time);
    const step = reading(hass, keys.partial_cycle);
    const warning = reading(hass, keys.warning_code);
    const deviceId = registryEntry(hass, root)?.device_id;
    const deviceName = hass.devices?.[deviceId]?.name;
    const name =
      config.name ||
      deviceName ||
      state?.attributes?.friendly_name ||
      root;
    const minutes = running
      ? estimateRemaining(remaining, elapsed, progress)
      : null;
    const wantEta =
      config.show_eta || (config.secondary || []).includes("eta");
    const etaDate = wantEta ? anchoredEta(this._eta, root, minutes) : null;
    const etaClock = etaDate ? clock(hass, etaDate) : "";
    const ctx = {
      statusText: statusState ? formatState(hass, statusState) : text.unavailable,
      program: program ? formatState(hass, program) : "",
      message: message ? formatState(hass, message) : "",
      step: step ? formatState(hass, step) : "",
      remainingText: remaining ? text.remaining(quantity(remaining)) : "",
      elapsedText: elapsed ? text.elapsed(quantity(elapsed)) : "",
      holdText: hold ? quantity(hold) : "",
      etaText: etaClock ? `${text.etaLabel} ${etaClock}` : "",
      percentText: progress === null ? "" : `${Math.round(progress)} %`,
      warning: warning ? formatState(hass, warning) : "",
      batchDay: quantity(reading(hass, keys.batch_day)),
      batchTotal: quantity(reading(hass, keys.batch_total)),
    };
    const primary = primaryText(config.primary, name, ctx) || name;
    const secondaryParts = (config.secondary || [])
      .filter((field) => !(config.show_eta && field === "eta" && etaClock))
      .map((field) => fieldText(field, ctx))
      .filter(Boolean);
    const showBar = Boolean(config.show_progress) && running;
    const showEta = Boolean(config.show_eta) && running && Boolean(etaClock);
    const metrics = [];
    for (const key of config.metrics || []) {
      const metric = reading(hass, keys[key]);
      if (metric) {
        metrics.push({ key, state: metric });
      }
    }
    const rgb = rgbFor(config.icon_color, statusKey);
    const badgeColor =
      statusKey === "fault" || statusKey === "aborted"
        ? COLORS.red
        : statusKey === "warning" || statusKey === "door_open"
          ? COLORS.amber
          : "";
    const card = document.createElement("ha-card");
    const hasExtra = showBar || metrics.length > 0;
    if (hasExtra) {
      card.classList.add("has-extra");
    }
    card.classList.add("action");
    card.setAttribute("role", "button");
    card.tabIndex = 0;
    const container = document.createElement("div");
    container.className = config.layout === "vertical" ? "container vertical" : "container";
    if (config.show_icon === false) {
      container.classList.add("no-icon");
    } else {
      const shape = document.createElement("div");
      shape.className = "shape";
      shape.style.setProperty("--melag-rgb", rgb);
      if (config.icon) {
        const icon = document.createElement("ha-icon");
        icon.icon = config.icon;
        shape.append(icon);
      } else {
        shape.append(symbol());
      }
      if (config.show_badge !== false && badgeColor && statusKey !== "running") {
        const badge = document.createElement("div");
        badge.className = "badge";
        badge.style.setProperty("--melag-badge", badgeColor);
        shape.append(badge);
      }
      container.append(shape);
    }
    const info = document.createElement("div");
    info.className = "info";
    const primaryEl = document.createElement("div");
    primaryEl.className = "primary";
    primaryEl.textContent = primary;
    info.append(primaryEl);
    if (secondaryParts.length) {
      const secondaryEl = document.createElement("div");
      secondaryEl.className = config.multiline_secondary ? "secondary multi" : "secondary";
      secondaryEl.textContent = config.multiline_secondary
        ? secondaryParts.join("\n")
        : secondaryParts.join(" · ");
      if (config.multiline_secondary) {
        secondaryEl.style.whiteSpace = "pre-line";
      }
      info.append(secondaryEl);
    }
    container.append(info);
    if (showEta) {
      const eta = document.createElement("div");
      eta.className = "eta";
      const time = document.createElement("div");
      time.className = "eta-time";
      time.textContent = etaClock;
      const label = document.createElement("div");
      label.className = "eta-label";
      label.textContent = text.etaLabel;
      eta.append(time, label);
      container.append(eta);
    }
    card.append(container);
    if (showBar) {
      const row = document.createElement("div");
      row.className = "bar-row";
      row.style.setProperty("--melag-rgb", rgb);
      if (config.layout === "vertical" || config.show_icon === false) {
        row.classList.add(config.layout === "vertical" ? "vertical" : "no-icon");
      }
      const track = document.createElement("div");
      track.className = "track";
      const fill = document.createElement("div");
      fill.className = progress === null ? "fill busy" : "fill";
      if (progress !== null) {
        fill.style.width = `${progress}%`;
      }
      track.append(fill);
      row.append(track);
      if (config.show_percent !== false && progress !== null) {
        const pct = document.createElement("div");
        pct.className = "pct";
        pct.textContent = `${Math.round(progress)} %`;
        row.append(pct);
      }
      card.append(row);
    }
    if (metrics.length) {
      const chips = document.createElement("div");
      chips.className = "chips";
      if (config.layout === "vertical") {
        chips.classList.add("vertical");
      }
      for (const metric of metrics) {
        const chip = document.createElement("div");
        chip.className = "chip";
        chip.style.setProperty("--melag-rgb", rgb);
        chip.title =
          registryEntry(hass, metric.state.entity_id)?.name ||
          metric.state.attributes.friendly_name ||
          "";
        const icon = document.createElement("ha-icon");
        icon.icon = iconFor(metric.key, metric.state);
        const value = document.createElement("span");
        value.textContent = quantity(hass, metric.state);
        chip.append(icon, value);
        chips.append(chip);
      }
      card.append(chips);
    }
    bindActions(card, this, config);
    const style = document.createElement("style");
    style.textContent = CARD_STYLE;
    this.shadowRoot.replaceChildren(style, card);
  }
}

function primaryText(kind, name, ctx) {
  if (kind === "status") {
    return ctx.statusText;
  }
  if (kind === "program") {
    return ctx.program;
  }
  if (kind === "message") {
    return ctx.message;
  }
  return name;
}

class MelagProgressCard extends MelagCard {
  constructor() {
    super();
    this._variant = "progress";
  }

  static getConfigElement() {
    return document.createElement("melag-progress-card-editor");
  }

  static getStubConfig(hass) {
    const entity = findStatus(hass);
    return { ...(entity ? { entity } : {}), ...defaults("progress") };
  }
}

class MelagCardEditor extends HTMLElement {
  constructor() {
    super();
    this._variant = "device";
  }

  setConfig(config) {
    this._config = { ...config };
    this._ensure();
  }

  set hass(hass) {
    this._hass = hass;
    this._ensure();
  }

  _ensure() {
    if (!this._hass || !this._config) {
      return;
    }
    if (!this._form) {
      this._build();
      return;
    }
    this._form.hass = this._hass;
  }

  _build() {
    const lang = language(this._hass);
    const text = TEXT[lang];
    const fields = FIELDS[lang];
    const colors = COLOR_LABELS[lang];
    const options = (keys) =>
      keys.map((value) => ({ value, label: fields[value] || value }));
    const form = document.createElement("ha-form");
    form.hass = this._hass;
    form.data = merged(this._variant, this._config);
    form.schema = [
      {
        name: "entity",
        required: true,
        selector: { entity: { domain: "sensor", integration: "melag" } },
      },
      {
        name: "appearance",
        type: "expandable",
        flatten: true,
        icon: "mdi:palette",
        schema: [
          { name: "name", selector: { text: {} } },
          { name: "icon", selector: { icon: {} } },
          { name: "show_icon", selector: { boolean: {} } },
          {
            name: "icon_color",
            selector: {
              select: {
                mode: "dropdown",
                options: [
                  { value: "state", label: text.colorState },
                  { value: "primary", label: text.colorPrimary },
                  ...Object.keys(COLORS).map((value) => ({
                    value,
                    label: colors[value] || value,
                  })),
                ],
              },
            },
          },
          {
            name: "layout",
            selector: {
              select: {
                mode: "box",
                options: [
                  { value: "horizontal", label: text.horizontal },
                  { value: "vertical", label: text.vertical },
                ],
              },
            },
          },
          {
            name: "primary",
            selector: {
              select: {
                mode: "dropdown",
                options: [
                  { value: "name", label: text.primaryName },
                  ...options(["status", "program", "message"]),
                ],
              },
            },
          },
          {
            name: "secondary",
            selector: {
              select: {
                multiple: true,
                mode: "dropdown",
                options: options(SECONDARY_FIELDS),
              },
            },
          },
          { name: "multiline_secondary", selector: { boolean: {} } },
          { name: "show_badge", selector: { boolean: {} } },
        ],
      },
      {
        name: "content",
        type: "expandable",
        flatten: true,
        icon: "mdi:view-dashboard-outline",
        schema: [
          {
            name: "metrics",
            selector: {
              select: {
                multiple: true,
                mode: "dropdown",
                options: options(METRIC_FIELDS),
              },
            },
          },
          { name: "show_progress", selector: { boolean: {} } },
          { name: "show_percent", selector: { boolean: {} } },
          { name: "show_eta", selector: { boolean: {} } },
        ],
      },
      {
        name: "interactions",
        type: "expandable",
        flatten: true,
        icon: "mdi:gesture-tap",
        schema: [
          { name: "tap_action", selector: { ui_action: {} } },
          { name: "hold_action", selector: { ui_action: {} } },
          { name: "double_tap_action", selector: { ui_action: {} } },
        ],
      },
    ];
    form.computeLabel = (schema) => {
      const labels = {
        entity: text.entity,
        appearance: text.appearance,
        content: text.content,
        interactions: text.interactions,
        name: text.name,
        icon: text.icon,
        show_icon: text.showIcon,
        icon_color: text.iconColor,
        layout: text.layout,
        primary: text.primary,
        secondary: text.secondary,
        multiline_secondary: text.multiline,
        show_badge: text.showBadge,
        metrics: text.metrics,
        show_progress: text.showProgress,
        show_percent: text.showPercent,
        show_eta: text.showEta,
        tap_action: text.tap,
        hold_action: text.hold,
        double_tap_action: text.doubleTap,
      };
      return labels[schema.name] || schema.name;
    };
    form.computeHelper = (schema) => {
      if (schema.name === "icon") {
        return text.iconHelp;
      }
      if (schema.name === "show_eta") {
        return text.etaHelp;
      }
      return "";
    };
    form.addEventListener("value-changed", (event) => {
      const value = event.detail.value;
      if (!value?.entity) {
        return;
      }
      this._config = value;
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config: this._config },
          bubbles: true,
          composed: true,
        }),
      );
    });
    this._form = form;
    this.replaceChildren(form);
  }
}

class MelagProgressCardEditor extends MelagCardEditor {
  constructor() {
    super();
    this._variant = "progress";
  }
}

if (!customElements.get("melag-device-card")) {
  customElements.define("melag-device-card", MelagCard);
}
if (!customElements.get("melag-progress-card")) {
  customElements.define("melag-progress-card", MelagProgressCard);
}
if (!customElements.get("melag-device-card-editor")) {
  customElements.define("melag-device-card-editor", MelagCardEditor);
}
if (!customElements.get("melag-progress-card-editor")) {
  customElements.define("melag-progress-card-editor", MelagProgressCardEditor);
}

window.customCards = window.customCards || [];
const CARD_LISTINGS = [
  {
    type: "melag-device-card",
    name: "MELAG-Gerät",
    description:
      "Status und Messwerte. Inoffiziell, nicht von MELAG. Unofficial, not affiliated with MELAG.",
  },
  {
    type: "melag-progress-card",
    name: "MELAG-Fortschritt",
    description:
      "Fortschrittsbalken und Fertigstellungszeit. Inoffiziell, nicht von MELAG. Unofficial, not affiliated with MELAG.",
  },
];
for (const listing of CARD_LISTINGS) {
  if (!window.customCards.some((card) => card.type === listing.type)) {
    window.customCards.push({
      ...listing,
      preview: true,
      documentationURL: "https://github.com/frest-de/ha-melag",
    });
  }
}
