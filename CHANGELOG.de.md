# Änderungsprotokoll

[English](CHANGELOG.md) · **Deutsch**

Alle nennenswerten Änderungen an Radiation Watch. Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionen folgen [Semantic Versioning](https://semver.org/lang/de/).

## [0.2.0] - 2026-12-21

### Hinzugefügt
- Neues Gerät **ODL Übersicht** mit der höchsten Ortsdosisleistung und der höchsten Stufe deiner gewählten Messstellen, einem Sensor „Irgendwo erhöht“ für eine Automation über alle Messstellen und dem höchsten Wert in Deutschland zur Information (ohne Stufe, weil einige Messstellen auf Granit immer über der ersten Schwelle liegen).

### Geändert
- Radiation Watch ist jetzt in der Standardliste von HACS. Du musst es nicht mehr als benutzerdefiniertes Repository eintragen; bestehende Installationen laufen weiter.

### Behoben
- Kartenkarte: Die Einstellungen sind jetzt ganz in deiner Sprache (die Auswahl der Ansicht zeigte Deutsch und Englisch zugleich), und Einheiten stehen nicht mehr doppelt da.

## [0.1.2] - 2026-12-04

### Geändert
- Kartenkarte: Die Deutschland-Ansicht startet jetzt eine Zoomstufe näher, zentriert auf dein Zuhause. Die neue Option `zoom` legt fest, wie viele Stufen (Voreinstellung `1`); mit `zoom: 0` siehst du wie bisher ganz Deutschland.

## [0.1.1] - 2026-12-04

### Behoben
- Kartenkarte: Die Karte zeigte in Home Assistant „Access blocked“, weil die Kachelserver von OpenStreetMap die Anfragen abgelehnt haben. Die Karte nutzt jetzt [basemap.de](https://basemap.de), die amtliche Webkarte des Bundesamts für Kartographie und Geodäsie (BKG): offene Daten, ohne Schlüssel und ohne Referer. Sie zeigt nur Deutschland. Im dunklen Design ist auch die Karte dunkel.

### Neu
- Kartenkarte: eine kurze Erklärung der Schwellen unter der Legende. Mit `show_explanation: false` blendest du sie aus.

## [0.1.0] - 2026-12-04

### Neu
- Messstellen des ODL-Messnetzes des BfS als Geräte: Ortsdosisleistung in μSv/h mit kosmischem Anteil und Anteil aus dem Boden, Stufe (normal, erhöht, deutlich erhöht, auffällig) und ein Binärsensor „Erhöht“ für Automationen.
- Einrichtung mit Messstellen sortiert nach Entfernung von zu Hause; die nächste funktionierende ist vorausgewählt. Messstellen und Schwellwerte lassen sich in den Optionen ändern.
- Schwellwerte voreingestellt auf 0,20 / 0,50 / 1,0 μSv/h.
- Eine Abfrage alle 10 Minuten für alle Messstellen.
- Kartenkarte `radiation-map-card`: ganz Deutschland mit gebündelten Messstellen, die jeweils den höchsten Wert zeigen, oder ein Umkreis um das Zuhause; eigene Messstellen hervorgehoben, Popup mit Details und Knopf für den Verlauf, helles und dunkles Design, Deutsch und Englisch.
