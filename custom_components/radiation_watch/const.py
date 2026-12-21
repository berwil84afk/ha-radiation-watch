"""Constants for Radiation Watch."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "radiation_watch"
VERSION: Final = "0.2.0"

CARD_URL: Final = f"/{DOMAIN}/radiation-map-card.js"
STATIC_URL: Final = f"/{DOMAIN}/static"

OVERVIEW_ID: Final = "overview"

CONF_STATIONS: Final = "stations"
CONF_ELEVATED: Final = "elevated"
CONF_HIGH: Final = "high"
CONF_ALERT: Final = "alert"

# µSv/h; at or above a value the level starts.
DEFAULT_THRESHOLDS: Final = {CONF_ELEVATED: 0.2, CONF_HIGH: 0.5, CONF_ALERT: 1.0}

LEVEL_NORMAL: Final = "normal"
LEVEL_ELEVATED: Final = "elevated"
LEVEL_HIGH: Final = "high"
LEVEL_ALERT: Final = "alert"
LEVELS: Final = [LEVEL_NORMAL, LEVEL_ELEVATED, LEVEL_HIGH, LEVEL_ALERT]

# Greek mu, as Home Assistant writes micro units.
UNIT: Final = "μSv/h"
UPDATE_INTERVAL: Final = timedelta(minutes=10)

BFS_URL: Final = (
    "https://www.imis.bfs.de/ogc/opendata/ows?service=WFS&version=1.1.0"
    "&request=GetFeature&typeName=opendata:odlinfo_odl_1h_latest"
    "&outputFormat=application/json"
)
ATTRIBUTION: Final = (
    "Data: Bundesamt für Strahlenschutz (ODL network), "
    "Datenlizenz Deutschland – Namensnennung – Version 2.0"
)
