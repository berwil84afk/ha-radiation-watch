<img src="custom_components/radiation_watch/brand/icon.png" alt="" width="96" align="right">

# Radiation Watch für Home Assistant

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

[English](README.md) · **Deutsch** · [Changelog](CHANGELOG.md) · [Änderungsprotokoll](CHANGELOG.de.md)

Radiation Watch holt die **Ortsdosisleistung** des Bundesamts für Strahlenschutz (BfS) nach Home Assistant. Das BfS betreibt in Deutschland rund 1.700 Messstellen (das ODL-Messnetz) und veröffentlicht für jede stündlich einen neuen Wert. Du wählst die Messstellen in deiner Nähe und bekommst Sensoren dafür; eine Kartenkarte zeigt alle Messstellen in Deutschland, eingefärbt nach Stufe.

![Kartenkarte von Radiation Watch](docs/map-card.png)

## Was du bekommst

Für jede gewählte Messstelle ein Gerät mit (die Entitäts-IDs richten sich nach der Sprache deiner Installation, auf Deutsch etwa `sensor.odl_<name>_ortsdosisleistung`; unten stehen die englischen):

| Entität | Bedeutung |
|---|---|
| `sensor.odl_<name>_dose_rate` | Ortsdosisleistung in μSv/h, der letzte Stundenmittelwert, mit Verlauf und Statistik. Attribute: kosmischer Anteil, Anteil aus dem Boden, Messzeitraum, geprüft, Status der Messstelle, Höhe, Entfernung von zu Hause, Koordinaten. |
| `sensor.odl_<name>_level` | `normal`, `elevated` (erhöht), `high` (deutlich erhöht) oder `alert` (auffällig), nach deinen Schwellwerten. |
| `binary_sensor.odl_<name>_elevated` | An ab der Stufe „erhöht“. Nutze ihn in einer Automation, etwa für eine Benachrichtigung. |

Dazu kommt ein Gerät **ODL Übersicht** (englisch `ODL overview`):

| Entität | Bedeutung |
|---|---|
| `sensor.odl_overview_highest_dose_rate` | Höchste Ortsdosisleistung deiner gewählten Messstellen. Attribute: welche Messstelle, ihre Entfernung, aktive und gewählte Messstellen. Defekte Messstellen zählen nicht. |
| `sensor.odl_overview_highest_level` | Höchste Stufe deiner gewählten Messstellen. |
| `binary_sensor.odl_overview_any_elevated` | An, solange irgendeine gewählte Messstelle mindestens „erhöht“ ist. Eine Automation für alle Messstellen. |
| `sensor.odl_overview_highest_dose_rate_in_germany` | Höchster Wert aller Messstellen in Deutschland im Regelbetrieb, zur Information. Attribute: welche Messstelle, ihre Entfernung, Median aller Messstellen. Er hat bewusst keine Stufe: Einige Messstellen auf Granit liegen immer über 0,20 μSv/h. |

Beispiel-Automation (in einer deutschen Installation heißen die IDs etwa `binary_sensor.odl_ubersicht_irgendwo_erhoht` und `sensor.odl_ubersicht_hochste_ortsdosisleistung`, ersetze sie dann):

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.odl_overview_any_elevated
    to: "on"
actions:
  - action: notify.notify
    data:
      message: >-
        Ortsdosisleistung erhöht: {{ states('sensor.odl_overview_highest_dose_rate') }} μSv/h
        bei {{ state_attr('sensor.odl_overview_highest_dose_rate', 'station_name') }}
```

Die Werte kommen alle 10 Minuten mit einer Abfrage für alle Messstellen (etwa 80 KB). Das BfS veröffentlicht einmal pro Stunde neue Werte. Ist der Dienst nicht erreichbar, sind die Entitäten bis zum nächsten erfolgreichen Abruf nicht verfügbar.

## Stufen

| Stufe | Voreinstellung | Bedeutung |
|---|---|---|
| 🟢 normal | unter 0,20 μSv/h | Natürlicher Hintergrund. In Deutschland meist 0,05 bis 0,18 μSv/h, im Gebirge und auf Granit höher. |
| 🟡 erhöht | ab 0,20 μSv/h | Erhöht, oft natürlich: Regen wäscht für einige Stunden Radon-Folgeprodukte aus der Luft. |
| 🟠 deutlich erhöht | ab 0,50 μSv/h | Deutlich erhöht. |
| 🔴 auffällig | ab 1,0 μSv/h | Auffällig. Schau ins [ODL-Info des BfS](https://odlinfo.bfs.de/) und in amtliche Meldungen. |

Die Schwellwerte änderst du in den Optionen. Sie sind eine Orientierung für dein Dashboard, kein amtliches Warnsystem: Das BfS vergleicht jede Messstelle mit ihrem eigenen üblichen Wert.

## Installation

### HACS (empfohlen)

Radiation Watch ist in der Standardliste von HACS.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=berwil84afk&repository=ha-radiation-watch&category=integration)

1. Klick auf den Knopf oben oder such in HACS nach **Radiation Watch**.
2. Lade die Integration herunter und starte Home Assistant neu.
3. Geh zu **Einstellungen › Geräte & Dienste › Integration hinzufügen** und wähle **Radiation Watch**.

### Von Hand

1. Kopiere den Ordner `custom_components/radiation_watch` nach `/config/custom_components/radiation_watch`.
2. Starte Home Assistant neu und füge die Integration wie in Schritt 3 oben hinzu.

## Einrichtung

Die Liste der Messstellen ist nach Entfernung von deinem Zuhause sortiert, die nächste funktionierende ist schon ausgewählt. Tippe einen Ortsnamen oder eine PLZ, um zu suchen. Weitere Messstellen und andere Schwellwerte stellst du später unter **Konfigurieren** ein. Eine entfernte Messstelle nimmt ihr Gerät mit.

## Kartenkarte

Die Integration bringt ihre eigene Dashboard-Karte mit; eine Ressource musst du nicht anlegen. Wähle **Radiation Watch** in der Kartenauswahl oder nutze YAML:

```yaml
type: custom:radiation-map-card
```

| Option | Voreinstellung | Bedeutung |
|---|---|---|
| `view` | `cluster` | `cluster`: ganz Deutschland, nahe Messstellen gebündelt. Jedes Bündel zeigt den **höchsten Wert** darin und nimmt dessen Farbe an, so fällt eine erhöhte Messstelle sofort auf. Ein Klick zoomt hinein. `radius`: nur die Messstellen im Umkreis um dein Zuhause. |
| `zoom` | `1` | Für `view: cluster`: so viele Zoomstufen näher an dein Zuhause, ausgehend von ganz Deutschland. `0` zeigt ganz Deutschland. |
| `radius` | `100` | Radius in km für `view: radius` |
| `height` | `400` | Höhe der Karte in Pixeln |
| `title` | Strahlung | Titel der Karte |
| `show_stations` | `true` | Deine Messstellen als Knöpfe unter der Karte; ein Klick springt zur Messstelle |
| `show_explanation` | `true` | Eine kurze Erklärung der Schwellen unter der Legende |

Ein Klick auf eine Messstelle zeigt Wert, kosmischen Anteil, Anteil aus dem Boden, Messzeitraum, Höhe und Entfernung. Deine eigenen Messstellen haben einen blauen Ring; ihr Popup hat einen Knopf **Verlauf**, der den Sensor öffnet. Oben rechts steht der höchste Wert auf der Karte. Die Karte folgt dem hellen oder dunklen Design von Home Assistant.

Die Karte nutzt [Leaflet](https://leafletjs.com/) und [Leaflet.markercluster](https://github.com/Leaflet/Leaflet.markercluster), die mit der Integration ausgeliefert werden, und die amtliche Webkarte [basemap.de](https://basemap.de) (© GeoBasis-DE / BKG, CC BY 4.0). basemap.de zeigt nur Deutschland, die Nachbarländer bleiben leer.

## Datenquelle

Daten: Bundesamt für Strahlenschutz, [ODL-Messnetz](https://odlinfo.bfs.de/), [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0). Radiation Watch steht in keiner Verbindung zum BfS.

## Entwicklung

```bash
pip install -r requirements_test.txt
pytest
```

`python dev/serve.py` liefert `dev/preview.html` aus; dort läuft die Karte mit echten BfS-Daten außerhalb von Home Assistant.

## Lizenz

MIT
