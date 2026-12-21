/*
 * Radiation Watch map card: all probes of the BfS ODL network on a map,
 * coloured by the thresholds of the integration.
 */
const RW_VERSION = "0.2.0";
const RW_STATIC = "/radiation_watch/static";
const RW_COLORS = { normal: "#2e9d4f", elevated: "#e8b400", high: "#ef7b10", alert: "#d32f2f", off: "#9aa0a6" };
const RW_REFRESH_MS = 5 * 60 * 1000;

const RW_TEXT = {
  en: {
    title: "Radiation",
    loading: "Loading …",
    not_setup: "Radiation Watch is not set up. Add the integration first.",
    failed: "The BfS data could not be loaded.",
    stale: "The last update failed; showing older values.",
    probes_de: "{n} probes in Germany",
    probes_radius: "{n} probes within {r} km",
    as_of: "as of {t}",
    highest: "highest value",
    normal: "normal", elevated: "elevated", high: "high", alert: "alert", off: "out of service",
    cosmic: "cosmic", terrestrial: "terrestrial", measured: "measured", height: "height",
    distance: "distance", status: "status", validated: "validated", unvalidated: "not validated",
    history: "History", home: "Home", unit: "values in µSv/h",
    source: "Data: Bundesamt für Strahlenschutz (ODL network), Datenlizenz Deutschland – Namensnennung 2.0",
    view: "View", view_cluster: "Germany, grouped", view_radius: "Around home",
    radius: "Radius", height_px: "Height", card_title: "Title", show_stations: "Show my probes below the map",
    show_explanation: "Explain the thresholds below the legend",
    zoom: "Zoom in on home (levels, Germany view)",
    explain: "Normal in Germany is about {low}–{top} µSv/h, a little more in the mountains. Rain can raise the value above {el} for a few hours because it washes natural radon out of the air. The thresholds are a guide, not an official warning: the BfS compares each probe with its own usual value.",
  },
  de: {
    title: "Strahlung",
    loading: "Lädt …",
    not_setup: "Radiation Watch ist nicht eingerichtet. Füge zuerst die Integration hinzu.",
    failed: "Die BfS-Daten konnten nicht geladen werden.",
    stale: "Der letzte Abruf ist fehlgeschlagen; angezeigt werden ältere Werte.",
    probes_de: "{n} Messstellen in Deutschland",
    probes_radius: "{n} Messstellen im Umkreis von {r} km",
    as_of: "Stand {t}",
    highest: "höchster Wert",
    normal: "normal", elevated: "erhöht", high: "deutlich erhöht", alert: "auffällig", off: "außer Betrieb",
    cosmic: "kosmisch", terrestrial: "Boden", measured: "Messung", height: "Höhe",
    distance: "Entfernung", status: "Status", validated: "geprüft", unvalidated: "ungeprüft",
    history: "Verlauf", home: "Zuhause", unit: "Werte in µSv/h",
    source: "Daten: Bundesamt für Strahlenschutz (ODL-Messnetz), Datenlizenz Deutschland – Namensnennung 2.0",
    view: "Ansicht", view_cluster: "Deutschland, gebündelt", view_radius: "Umkreis um Zuhause",
    radius: "Radius", height_px: "Höhe", card_title: "Titel", show_stations: "Meine Messstellen unter der Karte zeigen",
    show_explanation: "Schwellen unter der Legende erklären",
    zoom: "Auf Zuhause zoomen (Stufen, Deutschland-Ansicht)",
    explain: "Normal sind in Deutschland etwa {low}–{top} µSv/h, im Gebirge etwas mehr. Regen kann den Wert für einige Stunden über {el} heben, weil er natürliches Radon aus der Luft wäscht. Die Schwellen sind eine Orientierung, keine amtliche Warnung: Das BfS vergleicht jede Messstelle mit ihrem eigenen üblichen Wert.",
  },
};

function rwLang(hass) {
  const lang = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  return RW_TEXT[lang] ? lang : "en";
}

function rwText(hass, key, vars = {}) {
  const t = RW_TEXT[rwLang(hass)][key] ?? RW_TEXT.en[key] ?? key;
  return t.replace(/\{(\w+)\}/g, (_, k) => vars[k] ?? "");
}

let rwLibs = null;
function rwLoadLibs() {
  if (rwLibs) return rwLibs;
  const load = (src) => new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = resolve;
    s.onerror = () => reject(new Error(`Cannot load ${src}`));
    document.head.appendChild(s);
  });
  rwLibs = (async () => {
    if (!window.L) await load(`${RW_STATIC}/leaflet.js?v=1.9.4`);
    if (!window.L.markerClusterGroup) await load(`${RW_STATIC}/leaflet.markercluster.js?v=1.5.3`);
    return window.L;
  })();
  rwLibs.catch(() => { rwLibs = null; });
  return rwLibs;
}

function rwDistance(a, b) {
  const R = 6371, r = Math.PI / 180;
  const dLat = (b[0] - a[0]) * r, dLon = (b[1] - a[1]) * r;
  const x = Math.sin(dLat / 2) ** 2 + Math.cos(a[0] * r) * Math.cos(b[0] * r) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(x));
}

function rwEscape(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

class RadiationMapCard extends HTMLElement {
  static getStubConfig() {
    return { view: "cluster" };
  }

  static getConfigForm() {
    // The form is built without hass; take the language from the Home Assistant frontend instead.
    const hass = document.querySelector("home-assistant")?.hass;
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        {
          name: "view",
          selector: { select: { mode: "dropdown", options: [
            { value: "cluster", label: rwText(hass, "view_cluster") },
            { value: "radius", label: rwText(hass, "view_radius") },
          ] } },
        },
        { name: "zoom", selector: { number: { min: 0, max: 4, step: 0.5, mode: "box" } } },
        { name: "radius", selector: { number: { min: 10, max: 500, step: 10, mode: "box", unit_of_measurement: "km" } } },
        { name: "height", selector: { number: { min: 200, max: 1200, step: 20, mode: "box", unit_of_measurement: "px" } } },
        { name: "show_stations", selector: { boolean: {} } },
        { name: "show_explanation", selector: { boolean: {} } },
      ],
      computeLabel: (schema, hass) => rwText(hass, {
        title: "card_title", view: "view", radius: "radius", height: "height_px", show_stations: "show_stations",
        show_explanation: "show_explanation",
        zoom: "zoom",
      }[schema.name] || schema.name),
    };
  }

  setConfig(config) {
    const view = config.view || "cluster";
    if (!["cluster", "radius"].includes(view)) throw new Error("view must be 'cluster' or 'radius'");
    this._config = {
      view,
      radius: Number(config.radius) > 0 ? Number(config.radius) : 100,
      height: Number(config.height) > 0 ? Number(config.height) : 400,
      show_stations: config.show_stations !== false,
      show_explanation: config.show_explanation !== false,
      zoom: Number.isFinite(Number(config.zoom)) && config.zoom !== null && config.zoom !== "" ? Math.max(0, Math.min(4, Number(config.zoom))) : 1,
      title: config.title,
    };
    const prev = this._viewKey;
    this._viewKey = `${view}:${this._config.radius}:${this._config.zoom}`;
    if (prev && prev !== this._viewKey) this._fitted = false;
    if (this._map) this._render(true);
    if (this._root) this._applyHeight();
  }

  set hass(hass) {
    const first = !this._hass;
    const dark = hass?.themes?.darkMode;
    this._hass = hass;
    if (first) this._init();
    if (dark !== this._dark) {
      this._dark = dark;
      this._setTiles();
    }
  }

  getCardSize() {
    return Math.ceil((this._config?.height || 400) / 50) + (this._config?.show_explanation === false ? 3 : 4);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6, rows: Math.ceil((this._config?.height || 400) / 56) + (this._config?.show_explanation === false ? 3 : 4), min_rows: 6 };
  }

  connectedCallback() {
    if (this._hass && !this._timer) this._startTimer();
    if (this._map) setTimeout(() => this._map.invalidateSize(), 0);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._timer = null;
  }

  _t(key, vars) {
    return rwText(this._hass, key, vars);
  }

  _init() {
    this._root = this.attachShadow({ mode: "open" });
    this._root.innerHTML = `
      <link rel="stylesheet" href="${RW_STATIC}/leaflet.css?v=1.9.4">
      <link rel="stylesheet" href="${RW_STATIC}/MarkerCluster.css?v=1.5.3">
      <style>${RadiationMapCard.styles}</style>
      <ha-card>
        <div class="head">
          <div><div class="title"></div><div class="sub">${this._t("loading")}</div></div>
          <div class="worst"></div>
        </div>
        <div class="msg" hidden></div>
        <div class="map"></div>
        <div class="mine"></div>
        <div class="legend"></div>
        <div class="explain"></div>
        <div class="src">${rwEscape(this._t("source"))}</div>
      </ha-card>`;
    this._root.querySelector(".title").textContent = this._config.title || this._t("title");
    this._applyHeight();
    this._renderLegend();
    new ResizeObserver(() => this._map?.invalidateSize()).observe(this._root.querySelector(".map"));
    this._bindPopupButtons();
    this._setup();
  }

  _applyHeight() {
    const el = this._root.querySelector(".map");
    if (el) el.style.height = `${this._config.height}px`;
    const title = this._root.querySelector(".title");
    if (title && this._hass) title.textContent = this._config.title || this._t("title");
    const mine = this._root.querySelector(".mine");
    if (mine) mine.hidden = !this._config.show_stations;
    const explain = this._root.querySelector(".explain");
    if (explain) explain.hidden = !this._config.show_explanation;
  }

  async _setup() {
    try {
      this._L = await rwLoadLibs();
    } catch (err) {
      this._message(err.message);
      return;
    }
    const L = this._L;
    this._map = L.map(this._root.querySelector(".map"), { zoomControl: true, attributionControl: true, zoomSnap: 0.25 });
    this._setTiles();
    this._map.setView([51.2, 10.4], 6);
    await this._load();
    this._startTimer();
  }

  // basemap.de of the German Federal Agency for Cartography and Geodesy (BKG):
  // open data without key, and no Referer needed, which Home Assistant does not
  // send. OpenStreetMap blocked the card in Home Assistant ("Access blocked"),
  // and CARTO asks for an API key without a Referer.
  // It covers Germany only, which fits the ODL network.
  _setTiles() {
    if (!this._map) return;
    const style = this._dark ? "grau" : "farbe";
    this._root.querySelector(".map").classList.toggle("dark", !!this._dark);
    if (this._tiles?.options.rwStyle === style) return;
    if (this._tiles) this._map.removeLayer(this._tiles);
    this._tiles = this._L.tileLayer(
      `https://sgx.geodatenzentrum.de/wmts_basemapde/tile/1.0.0/de_basemapde_web_raster_${style}/default/GLOBAL_WEBMERCATOR/{z}/{y}/{x}.png`,
      {
        rwStyle: style,
        maxNativeZoom: 18,
        maxZoom: 19,
        attribution:
          `© <a href="https://basemap.de" target="_blank" rel="noreferrer">GeoBasis-DE / BKG</a> (${new Date().getFullYear()}) ` +
          '<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0</a>',
      },
    ).addTo(this._map);
  }

  _startTimer() {
    clearInterval(this._timer);
    this._timer = setInterval(() => this._load(), RW_REFRESH_MS);
  }

  async _load() {
    if (!this._hass || !this._map) return;
    try {
      this._data = await this._hass.callWS({ type: "radiation_watch/map" });
    } catch (err) {
      this._message(err?.code === "not_loaded" ? this._t("not_setup") : `${this._t("failed")} ${err?.message || ""}`);
      return;
    }
    this._message(this._data.ok ? "" : this._t("stale"));
    this._render(true);
  }

  _message(text) {
    const el = this._root.querySelector(".msg");
    el.textContent = text;
    el.hidden = !text;
  }

  _level(v) {
    const th = this._data?.thresholds || { elevated: 0.2, high: 0.5, alert: 1.0 };
    if (v == null) return "off";
    if (v >= th.alert) return "alert";
    if (v >= th.high) return "high";
    if (v >= th.elevated) return "elevated";
    return "normal";
  }

  _color(s) {
    return RW_COLORS[s.a ? this._level(s.v) : "off"];
  }

  _fmt(v, digits = 3) {
    if (v == null) return "–";
    return v.toLocaleString(this._hass?.locale?.language || "en", { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  _time(iso) {
    if (!iso) return "–";
    return new Date(iso).toLocaleTimeString(this._hass?.locale?.language || "en", { hour: "2-digit", minute: "2-digit" });
  }

  _home() {
    const c = this._hass?.config || {};
    return [Number(c.latitude) || 51.2, Number(c.longitude) || 10.4];
  }

  _renderLegend() {
    const th = this._data?.thresholds || { elevated: 0.2, high: 0.5, alert: 1.0 };
    const f = (v) => this._fmt(v, 2);
    const items = [
      ["normal", `< ${f(th.elevated)}`],
      ["elevated", `${f(th.elevated)}–${f(th.high)}`],
      ["high", `${f(th.high)}–${f(th.alert)}`],
      ["alert", `≥ ${f(th.alert)}`],
      ["off", ""],
    ];
    this._root.querySelector(".legend").innerHTML =
      items.map(([k, range]) => `<span><i style="background:${RW_COLORS[k]}"></i>${this._t(k)} ${range}</span>`).join("") +
      `<span>${this._t("unit")}</span>`;
    const explain = this._root.querySelector(".explain");
    explain.textContent = this._t("explain", { low: this._fmt(0.05, 2), top: this._fmt(0.18, 2), el: f(th.elevated) });
    explain.hidden = !this._config.show_explanation;
  }

  _popup(s, own) {
    const name = `<b>${rwEscape(s.n)}</b>${s.p ? ` (${rwEscape(s.p)})` : ""}`;
    if (!s.a) return `<div class="pop">${name}<br>${this._t("off")}${s.st ? ` (${rwEscape(s.st)})` : ""}</div>`;
    const lvl = this._level(s.v);
    const dist = Math.round(rwDistance(this._home(), [s.la, s.lo]));
    const btn = own ? `<button class="more" data-entity="${rwEscape(own)}">${this._t("history")}</button>` : "";
    return `<div class="pop">${name}<br>
      <span class="val" style="color:${RW_COLORS[lvl]}">${this._fmt(s.v)}</span> µSv/h · ${this._t(lvl)}
      <table>
        <tr><td>${this._t("cosmic")}</td><td>${this._fmt(s.c)}</td></tr>
        <tr><td>${this._t("terrestrial")}</td><td>${this._fmt(s.t)}</td></tr>
        <tr><td>${this._t("measured")}</td><td>${this._time(s.s)}–${this._time(s.e)}</td></tr>
        <tr><td>${this._t("height")}</td><td>${s.h ?? "–"} m</td></tr>
        <tr><td>${this._t("distance")}</td><td>${dist} km</td></tr>
        <tr><td>${this._t("status")}</td><td>${s.ok ? this._t("validated") : this._t("unvalidated")}</td></tr>
      </table>${btn}</div>`;
  }

  _marker(s, own) {
    const m = this._L.circleMarker([s.la, s.lo], {
      radius: own ? 9 : 6,
      fillColor: this._color(s),
      fillOpacity: 0.9,
      color: own ? "#03a9f4" : "#fff",
      weight: own ? 3 : 1,
    });
    m.bindPopup(() => this._popup(s, own));
    m.station = s;
    return m;
  }

  _clusterIcon(cluster) {
    const values = cluster.getAllChildMarkers().filter((m) => m.station.a).map((m) => m.station.v);
    const max = values.length ? Math.max(...values) : null;
    const lvl = max == null ? "off" : this._level(max);
    const label = max == null ? "–" : this._fmt(max, 2);
    const title = `${cluster.getChildCount()} · ${this._t("highest")} ${this._fmt(max)} µSv/h`;
    return this._L.divIcon({
      html: `<div class="cl" title="${rwEscape(title)}" style="background:${RW_COLORS[lvl]}">${label}</div>`,
      className: "rw-cluster",
      iconSize: [40, 40],
    });
  }

  _render(fit = false) {
    if (!this._map || !this._data) return;
    const L = this._L;
    const map = this._map;
    const home = this._home();
    const stations = this._data.stations || [];
    const own = this._data.own || {};
    const radius = this._config.view === "radius" ? this._config.radius : null;
    const shown = radius ? stations.filter((s) => rwDistance(home, [s.la, s.lo]) <= radius) : stations;

    if (this._layer) map.removeLayer(this._layer);
    if (this._homeMarker) map.removeLayer(this._homeMarker);
    if (this._circle) map.removeLayer(this._circle);
    this._circle = null;

    this._layer = radius
      ? L.featureGroup()
      : L.markerClusterGroup({ maxClusterRadius: 60, showCoverageOnHover: false, iconCreateFunction: (c) => this._clusterIcon(c) });
    const ownMarkers = [];
    for (const s of shown) {
      if (own[s.id] !== undefined) continue;
      this._layer.addLayer(this._marker(s, null));
    }
    for (const s of stations) {
      if (own[s.id] === undefined) continue;
      const m = this._marker(s, own[s.id] || "");
      ownMarkers.push(m);
      this._layer.addLayer(m);
    }
    map.addLayer(this._layer);

    this._homeMarker = L.marker(home, {
      icon: L.divIcon({ html: '<ha-icon icon="mdi:home"></ha-icon>', className: "rw-home", iconSize: [26, 26] }),
      zIndexOffset: 1000,
      keyboard: false,
    }).bindTooltip(this._t("home")).addTo(map);

    if (radius) {
      this._circle = L.circle(home, { radius: radius * 1000, color: "#03a9f4", weight: 1, fill: false, dashArray: "4 4", interactive: false }).addTo(map);
    }
    if (fit && !this._fitted) {
      this._fitted = true;
      map.invalidateSize();
      if (this._circle) map.fitBounds(this._circle.getBounds(), { padding: [10, 10], animate: false });
      else {
        // Fit Germany, then zoom in on home by the configured number of levels.
        map.fitBounds([[47.2, 5.8], [55.1, 15.1]], { animate: false });
        if (this._config.zoom > 0) map.setView(home, map.getZoom() + this._config.zoom, { animate: false });
      }
    }

    const active = shown.filter((s) => s.a && s.v != null);
    const worst = active.reduce((a, b) => (a && a.v >= b.v ? a : b), null);
    const ends = stations.map((s) => s.e).filter(Boolean).sort();
    const asOf = ends.length ? this._t("as_of", { t: this._time(ends[ends.length - 1]) }) : "";
    const count = radius ? this._t("probes_radius", { n: shown.length, r: radius }) : this._t("probes_de", { n: shown.length });
    this._root.querySelector(".sub").textContent = [count, asOf].filter(Boolean).join(" · ");
    this._root.querySelector(".worst").innerHTML = worst
      ? `${this._t("highest")}<b style="color:${this._color(worst)}">${this._fmt(worst.v)}</b>${rwEscape(worst.n)}`
      : "";

    const mine = this._root.querySelector(".mine");
    mine.hidden = !this._config.show_stations || !ownMarkers.length;
    mine.innerHTML = ownMarkers.map((m) => {
      const s = m.station;
      const dist = Math.round(rwDistance(home, [s.la, s.lo]));
      return `<button class="chip" data-id="${rwEscape(s.id)}"><span class="dot" style="background:${this._color(s)}"></span>
        <span>${rwEscape(s.n)}<small>${s.a ? `${this._fmt(s.v)} µSv/h` : this._t("off")} · ${dist} km</small></span></button>`;
    }).join("");
    mine.querySelectorAll(".chip").forEach((chip) => {
      chip.onclick = () => {
        const m = ownMarkers.find((x) => x.station.id === chip.dataset.id);
        if (!m) return;
        if (this._layer.zoomToShowLayer) this._layer.zoomToShowLayer(m, () => m.openPopup());
        else { map.setView(m.getLatLng(), Math.max(map.getZoom(), 10)); m.openPopup(); }
      };
    });
    this._renderLegend();
  }

  // Popup buttons live inside Leaflet's DOM; one listener per card is enough.
  _bindPopupButtons() {
    this._root.querySelector(".map").addEventListener("click", (ev) => {
      const btn = ev.composedPath().find((el) => el.classList?.contains("more"));
      if (!btn) return;
      this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: btn.dataset.entity }, bubbles: true, composed: true }));
    });
  }

  static get styles() {
    return `
      :host { display: block; }
      ha-card { overflow: hidden; height: 100%; display: flex; flex-direction: column; }
      .head { padding: 14px 16px 10px; display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; }
      .title { font-size: var(--ha-card-header-font-size, 20px); font-weight: 400; color: var(--ha-card-header-color, var(--primary-text-color)); }
      .sub { font-size: 12px; color: var(--secondary-text-color); margin-top: 2px; }
      .worst { text-align: right; font-size: 12px; color: var(--secondary-text-color); }
      .worst b { display: block; font-size: 20px; font-weight: 500; }
      .msg { margin: 0 16px 10px; padding: 8px 10px; border-radius: 8px; font-size: 13px;
        background: rgba(var(--rgb-warning-color, 255, 166, 0), .15); color: var(--primary-text-color); }
      .map { flex: 1 1 auto; min-height: 200px; z-index: 0; background: #f4f4f2; }
      .map.dark { background: #1f2124; }
      /* basemap.de has no dark style: the grey style, inverted. */
      .map.dark .leaflet-tile-pane { filter: invert(1) hue-rotate(180deg) brightness(.85) contrast(.9); }
      .map.dark .leaflet-control-attribution { background: rgba(31, 33, 36, .8); color: #aaa; }
      .map.dark .leaflet-control-attribution a { color: #8ab4f8; }
      .map.dark .leaflet-bar a { background: #2b2e33; color: #e7e9ec; border-bottom-color: #44474d; }
      .mine { display: flex; gap: 8px; padding: 10px 16px 0; overflow-x: auto; }
      .mine[hidden] { display: none; }
      .chip { flex: 0 0 auto; display: flex; align-items: center; gap: 8px; border: 1px solid var(--divider-color);
        border-radius: 10px; padding: 6px 10px; cursor: pointer; font: inherit; font-size: 13px; text-align: left;
        background: none; color: var(--primary-text-color); }
      .chip .dot { width: 12px; height: 12px; border-radius: 50%; flex: none; }
      .chip small { color: var(--secondary-text-color); display: block; font-size: 11px; }
      .legend { display: flex; flex-wrap: wrap; gap: 4px 12px; padding: 10px 16px 4px; font-size: 12px; color: var(--secondary-text-color); }
      .legend span { display: inline-flex; align-items: center; gap: 5px; }
      .legend i { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
      .explain { padding: 2px 16px 6px; font-size: 11px; line-height: 1.45; color: var(--secondary-text-color); }
      .explain[hidden] { display: none; }
      .src { padding: 0 16px 12px; font-size: 11px; color: var(--secondary-text-color); }
      .pop { font-family: var(--paper-font-body1_-_font-family, inherit); }
      .pop b { font-size: 14px; }
      .pop table { border-collapse: collapse; margin-top: 4px; font-size: 12px; }
      .pop td { padding: 1px 8px 1px 0; }
      .pop .val { font-size: 18px; font-weight: 600; }
      .pop .more { margin-top: 6px; border: none; border-radius: 6px; padding: 4px 10px; cursor: pointer;
        background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); font: inherit; font-size: 12px; }
      .rw-cluster { background: none; border: none; }
      .cl { width: 40px; height: 40px; border-radius: 50%; color: #fff; font-weight: 600; font-size: 13px;
        display: flex; align-items: center; justify-content: center; text-shadow: 0 0 2px rgba(0,0,0,.35);
        border: 2px solid rgba(255,255,255,.85); box-shadow: 0 0 0 1px rgba(0,0,0,.25); box-sizing: border-box; }
      .rw-home { background: none; border: none; color: #fff; }
      .rw-home ha-icon { --mdc-icon-size: 18px; display: flex; align-items: center; justify-content: center;
        width: 26px; height: 26px; border-radius: 50%; background: var(--primary-color, #03a9f4);
        box-shadow: 0 0 0 2px #fff, 0 1px 3px rgba(0,0,0,.4); }
    `;
  }
}

if (!customElements.get("radiation-map-card")) {
  customElements.define("radiation-map-card", RadiationMapCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "radiation-map-card",
    name: "Radiation Watch",
    description: "Ambient dose rate of the BfS ODL network on a map / Ortsdosisleistung des BfS auf einer Karte",
    preview: false,
    documentationURL: "https://github.com/berwil84afk/ha-radiation-watch",
  });
  console.info(`%c RADIATION-MAP-CARD %c ${RW_VERSION} `, "background:#2e9d4f;color:#fff", "background:#444;color:#fff");
}
