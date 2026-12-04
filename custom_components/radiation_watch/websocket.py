"""WebSocket command for the map card: all probes, thresholds and own probes."""

from __future__ import annotations

from typing import Any

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .api import Station
from .const import DOMAIN


@callback
def async_register(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_map)


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def station_payload(station: Station) -> dict[str, Any]:
    """Short keys: the map gets about 1,700 of these."""
    return {
        "id": station.id,
        "n": station.name,
        "p": station.postcode,
        "la": station.latitude,
        "lo": station.longitude,
        "v": station.value,
        "c": station.cosmic,
        "t": station.terrestrial,
        "a": station.active,
        "st": station.status_text,
        "s": _iso(station.start),
        "e": _iso(station.end),
        "h": station.height,
        "ok": station.validated,
    }


@websocket_api.websocket_command({"type": f"{DOMAIN}/map"})
@callback
def ws_map(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    entries = [
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.state is ConfigEntryState.LOADED
    ]
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "Radiation Watch is not set up")
        return
    coordinator = entries[0].runtime_data
    data: dict[str, Station] = coordinator.data or {}

    registry = er.async_get(hass)
    own = {}
    for station_id in coordinator.station_ids:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{station_id}_dose_rate")
        own[station_id] = entity_id

    connection.send_result(
        msg["id"],
        {
            "thresholds": coordinator.thresholds.as_dict(),
            "own": own,
            "ok": coordinator.last_update_success,
            "fetched": _iso(coordinator.fetched_at),
            "stations": [station_payload(s) for s in data.values()],
        },
    )
