<img src="custom_components/radiation_watch/brand/icon.png" alt="" width="96" align="right">

# Radiation Watch for Home Assistant

<p align="center">
  <a href="https://github.com/berwil84afk/ha-radiation-watch/releases"><img src="https://img.shields.io/github/v/release/berwil84afk/ha-radiation-watch" alt="Release"></a>
  <picture><img src="https://img.shields.io/github/last-commit/berwil84afk/ha-radiation-watch" alt="Last commit"></picture>
  <picture><img src="https://img.shields.io/github/commit-activity/m/berwil84afk/ha-radiation-watch" alt="Commit activity"></picture>
  <a href="https://github.com/berwil84afk/ha-radiation-watch/issues"><img src="https://img.shields.io/github/issues/berwil84afk/ha-radiation-watch" alt="Issues"></a>
  <picture><img src="https://img.shields.io/badge/dynamic/json?color=41BDF5&logo=home-assistant&label=Active%20installations&cacheSeconds=15600&url=https://analytics.home-assistant.io/custom_integrations.json&query=$.radiation_watch.total" alt="Active installations"></picture>
  <a href="https://hacs.xyz/"><img src="https://img.shields.io/badge/HACS-Default-41BDF5.svg" alt="HACS Default"></a>
  <picture><img src="https://img.shields.io/badge/Home%20Assistant-2025.2%2B-18BCF2.svg" alt="Home Assistant 2025.2+"></picture>
  <a href="https://github.com/berwil84afk/ha-radiation-watch/actions/workflows/validate.yml"><img src="https://github.com/berwil84afk/ha-radiation-watch/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="https://buymeacoffee.com/berwil84afk"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black" alt="Buy me a coffee"></a>
</p>

**English** · [Deutsch](README.de.md) · [Changelog](CHANGELOG.md) · [Änderungsprotokoll](CHANGELOG.de.md)

Radiation Watch brings the **ambient gamma dose rate** of the German Federal Office for Radiation Protection (Bundesamt für Strahlenschutz, BfS) into Home Assistant. The BfS runs about 1,700 probes across Germany (the ODL network) and publishes a new hourly value for each of them. You pick the probes near you and get sensors for them; a map card shows all probes in Germany, coloured by level.

![Radiation Watch map card](docs/map-card.png)

## What you get

For every probe you choose, a device with (the entity IDs follow the language of your installation, in German for example `sensor.odl_<name>_ortsdosisleistung`):

| Entity | Meaning |
|---|---|
| `sensor.odl_<name>_dose_rate` | Dose rate in μSv/h, the latest hourly mean, with history and statistics. Attributes: cosmic and terrestrial share, measurement period, validated, probe status, height, distance from home, coordinates. |
| `sensor.odl_<name>_level` | `normal`, `elevated`, `high` or `alert`, by your thresholds. |
| `binary_sensor.odl_<name>_elevated` | On from the level `elevated` upwards. Use it in an automation, for example to send a notification. |

In addition there is one device **ODL overview** (German `ODL Übersicht`):

| Entity | Meaning |
|---|---|
| `sensor.odl_overview_highest_dose_rate` | Highest dose rate of your chosen probes. Attributes: which probe, its distance, active and chosen probes. Defect probes don't count. |
| `sensor.odl_overview_highest_level` | Highest level of your chosen probes. |
| `binary_sensor.odl_overview_any_elevated` | On while any chosen probe is `elevated` or above. One automation for all probes. |
| `sensor.odl_overview_highest_dose_rate_in_germany` | Highest value of all probes in Germany in regular operation, for information. Attributes: which probe, its distance, median of all probes. It has no level on purpose: a few probes on granite are always above 0.20 μSv/h. |

Example automation:

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.odl_overview_any_elevated
    to: "on"
actions:
  - action: notify.notify
    data:
      message: >-
        Dose rate elevated: {{ states('sensor.odl_overview_highest_dose_rate') }} μSv/h
        at {{ state_attr('sensor.odl_overview_highest_dose_rate', 'station_name') }}
```

Values are fetched every 10 minutes in one request for all probes (about 80 KB). The BfS publishes new values once an hour. If the service cannot be reached, the entities become unavailable until the next successful update.

## Levels

| Level | Default | Meaning |
|---|---|---|
| 🟢 normal | below 0.20 μSv/h | Natural background. In Germany it is usually 0.05 to 0.18 μSv/h, higher in the mountains and on granite. |
| 🟡 elevated | from 0.20 μSv/h | Raised, often for natural reasons: rain washes radon decay products out of the air for a few hours. |
| 🟠 high | from 0.50 μSv/h | Clearly raised. |
| 🔴 alert | from 1.0 μSv/h | Conspicuous. Check the [BfS ODL-Info](https://odlinfo.bfs.de/) and official announcements. |

You can change the thresholds in the options. They are a guide for your dashboard, not an official warning system: the BfS itself compares each probe with its own usual value.

## Installation

### HACS (recommended)

Radiation Watch is in the HACS default list.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=berwil84afk&repository=ha-radiation-watch&category=integration)

1. Click the button above, or search for **Radiation Watch** in HACS.
2. Download it and restart Home Assistant.
3. Go to **Settings › Devices & services › Add integration** and pick **Radiation Watch**.

### Manual

1. Copy the folder `custom_components/radiation_watch` to `/config/custom_components/radiation_watch`.
2. Restart Home Assistant and add the integration as in step 3 above.

## Setup

The list of probes is sorted by distance from your home location, and the nearest working probe is already selected. Type a place name or a postcode to search. You can add more probes and change the thresholds later under **Configure**. A removed probe takes its device with it.

## Map card

The integration brings its own dashboard card; you don't need to add a resource. Pick **Radiation Watch** in the card picker or use YAML:

```yaml
type: custom:radiation-map-card
```

| Option | Default | Meaning |
|---|---|---|
| `view` | `cluster` | `cluster`: all of Germany, nearby probes grouped. Each group shows the **highest value** in it and takes its colour, so a raised probe stands out at first glance. Click a group to zoom in. `radius`: only the probes around your home. |
| `zoom` | `1` | For `view: cluster`: zoom in on your home by this many levels from the view of all of Germany. `0` shows all of Germany. |
| `radius` | `100` | Radius in km for `view: radius` |
| `height` | `400` | Height of the map in pixels |
| `title` | Radiation / Strahlung | Card title |
| `show_stations` | `true` | Show your probes as buttons below the map; a click jumps to the probe |
| `show_explanation` | `true` | Show a short explanation of the thresholds below the legend |

Click a probe for its value, cosmic and terrestrial share, measurement period, height and distance. Your own probes have a blue ring; their popup has a **History** button that opens the sensor. In the top right the card shows the highest value on the map. The map follows the light or dark theme of Home Assistant.

The map uses [Leaflet](https://leafletjs.com/) and [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster), shipped with the integration, and the official web map [basemap.de](https://basemap.de) (© GeoBasis-DE / BKG, CC BY 4.0). basemap.de covers Germany only, so neighbouring countries stay blank.

## Data source

Data: Bundesamt für Strahlenschutz, [ODL network](https://odlinfo.bfs.de/), [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0). Radiation Watch is not affiliated with the BfS.

## Development

```bash
pip install -r requirements_test.txt
pytest
```

`python dev/serve.py` serves `dev/preview.html`, which runs the card with live BfS data outside Home Assistant.

## License

MIT
