const TEXT = {
  de: {
    pick: "Status-Entität eines MELAG-Geräts",
    missing: "Eine Status-Entität wählen.",
    unofficial: "Inoffiziell, nicht von MELAG",
    running: "Programm läuft",
    remaining: (minutes) => `noch ${minutes} min`,
    progress: (percent) => `${percent} %`,
  },
  en: {
    pick: "Status entity of a MELAG device",
    missing: "Pick a status entity.",
    unofficial: "Unofficial, not by MELAG",
    running: "Program running",
    remaining: (minutes) => `${minutes} min left`,
    progress: (percent) => `${percent} %`,
  },
};

const METRIC_KEYS = [
  "chamber_temperature",
  "chamber_pressure",
  "a0",
  "conductivity",
  "conductivity_sump",
  "batch_day",
];

function language(hass) {
  const code = hass?.locale?.language || hass?.language || "en";
  return code.startsWith("de") ? TEXT.de : TEXT.en;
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

class MelagDeviceCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("melag-device-card-editor");
  }

  static getStubConfig(hass) {
    const entity = Object.keys(hass.states || {}).find((id) => {
      const info = registryEntry(hass, id);
      return info?.platform === "melag" && info?.translation_key === "status";
    });
    return { entity: entity || "" };
  }

  setConfig(config) {
    if (!config.entity) {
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
    const text = language(hass);
    const root = this._config.entity;
    const state = hass.states[root];
    const keys = siblings(hass, root);
    const status = reading(hass, keys.status || root);
    const program = reading(hass, keys.program);
    const message = reading(hass, keys.message);
    const progress = percentOf(reading(hass, keys.program_progress));
    const running = reading(hass, keys.running)?.state === "on";
    const remaining = reading(hass, keys.remaining_minutes);
    const step = reading(hass, keys.partial_cycle);
    const showBar = running || progress !== null;
    const deviceId = registryEntry(hass, root)?.device_id;
    const deviceName = hass.devices?.[deviceId]?.name;
    const name = deviceName || state?.attributes?.friendly_name || root;

    const metrics = [];
    for (const key of METRIC_KEYS) {
      const metric = reading(hass, keys[key]);
      if (!metric || metrics.length >= 3) {
        continue;
      }
      metrics.push(metric);
    }

    const parts = [];
    if (step) {
      parts.push(step.state);
    }
    if (remaining) {
      parts.push(text.remaining(remaining.state));
    } else if (progress !== null) {
      parts.push(text.progress(Math.round(progress)));
    } else if (running) {
      parts.push(text.running);
    }
    const barLabel = parts.join(" · ");

    const fillClass = progress === null ? "fill busy" : "fill";
    const fillStyle = progress === null ? "" : `style="width:${progress}%"`;
    const card = document.createElement("ha-card");
    card.innerHTML = `
      <style>
        .melag { padding: 16px; }
        .head { display: flex; gap: 12px; align-items: center; }
        .symbol { width: 40px; height: 40px; flex: 0 0 auto; }
        .name { font-size: 1.1rem; font-weight: 500; }
        .note { opacity: 0.7; font-size: 0.8rem; margin-top: 2px; }
        .status { margin-top: 12px; font-size: 1.25rem; }
        .program, .message { margin-top: 4px; }
        .message { opacity: 0.8; }
        .track {
          margin-top: 12px;
          height: 8px;
          border-radius: 999px;
          background: var(--divider-color, rgba(127, 127, 127, 0.35));
          overflow: hidden;
        }
        .fill {
          height: 100%;
          border-radius: 999px;
          background: var(--primary-color);
        }
        .fill.busy {
          width: 35%;
          animation: melag-slide 1.4s ease-in-out infinite;
        }
        .bar-label { margin-top: 6px; font-size: 0.85rem; opacity: 0.8; }
        .metrics {
          display: flex;
          gap: 12px;
          margin-top: 14px;
        }
        .metric { flex: 1; min-width: 0; }
        .metric .k { opacity: 0.7; font-size: 0.75rem; }
        .metric .v { font-size: 1rem; }
        @keyframes melag-slide {
          0% { margin-left: 0; }
          50% { margin-left: 65%; }
          100% { margin-left: 0; }
        }
      </style>
      <div class="melag">
        <div class="head">
          ${symbolSvg()}
          <div>
            <div class="name"></div>
            <div class="note"></div>
          </div>
        </div>
        <div class="status"></div>
        <div class="program"></div>
        <div class="message"></div>
        ${
          showBar
            ? `<div class="track"><div class="${fillClass}" ${fillStyle}></div></div>
               <div class="bar-label"></div>`
            : ""
        }
        ${
          metrics.length
            ? `<div class="metrics">${metrics
                .map(
                  () =>
                    '<div class="metric"><div class="k"></div><div class="v"></div></div>',
                )
                .join("")}</div>`
            : ""
        }
      </div>
    `;
    card.querySelector(".name").textContent = name;
    card.querySelector(".note").textContent = text.unofficial;
    card.querySelector(".status").textContent = status?.state ?? "";
    card.querySelector(".program").textContent = program?.state ?? "";
    card.querySelector(".message").textContent = message?.state ?? "";
    const label = card.querySelector(".bar-label");
    if (label) {
      label.textContent = barLabel;
    }
    const cells = card.querySelectorAll(".metric");
    metrics.forEach((metric, index) => {
      const cell = cells[index];
      cell.querySelector(".k").textContent =
        metric.attributes.friendly_name || "";
      const unit = metric.attributes.unit_of_measurement;
      cell.querySelector(".v").textContent = unit
        ? `${metric.state} ${unit}`
        : metric.state;
    });
    this.replaceChildren(card);
  }
}

class MelagDeviceCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _render() {
    if (!this._hass || !this._config) {
      return;
    }
    const text = language(this._hass);
    const picker = document.createElement("ha-entity-picker");
    picker.hass = this._hass;
    picker.includeDomains = ["sensor"];
    picker.label = text.pick;
    picker.value = this._config.entity || "";
    picker.entityFilter = (entity) => {
      const info = registryEntry(this._hass, entity.entity_id);
      return info?.platform === "melag" && info?.translation_key === "status";
    };
    picker.addEventListener("value-changed", (event) => {
      const entity = event.detail.value;
      if (!entity) {
        return;
      }
      this._config = { ...this._config, entity };
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config: this._config },
          bubbles: true,
          composed: true,
        }),
      );
    });
    const note = document.createElement("div");
    note.style.opacity = "0.75";
    note.style.marginTop = "8px";
    note.textContent = text.unofficial;
    this.replaceChildren(picker, note);
  }
}

function symbolSvg() {
  return `
    <svg class="symbol" viewBox="0 0 64 64" aria-hidden="true">
      <rect x="2" y="2" width="60" height="60" rx="16" fill="#1C6E82"/>
      <g fill="none" stroke="#fff" stroke-width="2.35" stroke-linecap="round">
        <path d="M21.5 23.2C21.5 17.6 27.2 17.6 27.2 23.2"/>
        <path d="M29.2 22C29.2 15.2 34.8 15.2 34.8 22"/>
        <path d="M36.8 23.2C36.8 17.6 42.5 17.6 42.5 23.2"/>
        <rect x="16.5" y="28.5" width="31" height="21" rx="6.5"/>
        <circle cx="32" cy="39" r="5"/>
      </g>
    </svg>
  `;
}

if (!customElements.get("melag-device-card")) {
  customElements.define("melag-device-card", MelagDeviceCard);
}
if (!customElements.get("melag-device-card-editor")) {
  customElements.define("melag-device-card-editor", MelagDeviceCardEditor);
}

window.customCards = window.customCards || [];
if (!window.customCards.some((card) => card.type === "melag-device-card")) {
  window.customCards.push({
    type: "melag-device-card",
    name: "MELAG-Gerät (inoffiziell)",
    description:
      "Status und Programmfortschritt. Inoffiziell, nicht von MELAG. Unofficial device card, not affiliated with MELAG.",
    preview: true,
    documentationURL: "https://github.com/frest-de/ha-melag",
  });
}
