# Changelog

**English** · [Deutsch](CHANGELOG.de.md)

All notable changes to Radiation Watch. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-12-21

### Added
- New device **ODL overview** with the highest dose rate and the highest level of your chosen probes, an "any elevated" binary sensor for one automation for all probes, and the highest dose rate in Germany for information (no level, as some probes on granite are always above the first threshold).

### Changed
- Radiation Watch is now in the HACS default list. You no longer need to add it as a custom repository; existing installations keep working.

### Fixed
- Map card: the settings are now fully in your language (the view choice showed German and English at once), and units are no longer shown twice.

## [0.1.2] - 2026-12-04

### Changed
- Map card: the Germany view now starts one zoom level closer, centred on your home. The new option `zoom` sets how many levels (default `1`); `zoom: 0` shows all of Germany as before.

## [0.1.1] - 2026-12-04

### Fixed
- Map card: the map showed "Access blocked" in Home Assistant because OpenStreetMap's tile servers refused the requests. The card now uses [basemap.de](https://basemap.de), the official web map of the German Federal Agency for Cartography and Geodesy (BKG): open data, no key, no Referer needed. It shows Germany only. In a dark theme the map is dark as well.

### Added
- Map card: a short explanation of the thresholds below the legend. Turn it off with `show_explanation: false`.

## [0.1.0] - 2026-12-04

### Added
- Probes of the BfS ODL network as devices: dose rate in μSv/h with cosmic and terrestrial share, level (normal, elevated, high, alert) and an "elevated" binary sensor for automations.
- Setup with the probes sorted by distance from home; the nearest working probe is preselected. Probes and thresholds can be changed in the options.
- Thresholds 0.20 / 0.50 / 1.0 μSv/h by default.
- One request every 10 minutes for all probes.
- Map card `radiation-map-card`: all of Germany with grouped probes showing the highest value in each group, or a radius around home; own probes highlighted, popup with details and a history button, light and dark theme, German and English.
