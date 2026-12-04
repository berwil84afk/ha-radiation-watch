# Änderungsprotokoll

[English](CHANGELOG.md) · **Deutsch**

Alle nennenswerten Änderungen an Radiation Watch. Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionen folgen [Semantic Versioning](https://semver.org/lang/de/).

## [0.1.0] - 2026-12-04

### Neu
- Messstellen des ODL-Messnetzes des BfS als Geräte: Ortsdosisleistung in μSv/h mit kosmischem Anteil und Anteil aus dem Boden, Stufe (normal, erhöht, deutlich erhöht, auffällig) und ein Binärsensor „Erhöht“ für Automationen.
- Einrichtung mit Messstellen sortiert nach Entfernung von zu Hause; die nächste funktionierende ist vorausgewählt. Messstellen und Schwellwerte lassen sich in den Optionen ändern.
- Schwellwerte voreingestellt auf 0,20 / 0,50 / 1,0 μSv/h.
- Eine Abfrage alle 10 Minuten für alle Messstellen.
- Kartenkarte `radiation-map-card`: ganz Deutschland mit gebündelten Messstellen, die jeweils den höchsten Wert zeigen, oder ein Umkreis um das Zuhause; eigene Messstellen hervorgehoben, Popup mit Details und Knopf für den Verlauf, helles und dunkles Design, Deutsch und Englisch.
