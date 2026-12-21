"""Radiation Watch: ambient dose rate of the BfS ODL network in Home Assistant."""

from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_COMPONENT_LOADED, Platform
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.typing import ConfigType

from . import websocket
from .const import CARD_URL, DOMAIN, OVERVIEW_ID, STATIC_URL, VERSION
from .coordinator import RadiationCoordinator

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
WWW = Path(__file__).parent / "www"

type RadiationConfigEntry = ConfigEntry[RadiationCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the map card and its libraries; no resource needs to be added by hand."""
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(CARD_URL, str(WWW / "radiation-map-card.js"), cache_headers=False),
            StaticPathConfig(STATIC_URL, str(WWW / "lib"), cache_headers=True),
        ]
    )
    _async_register_card(hass)
    websocket.async_register(hass)
    return True


@callback
def _async_register_card(hass: HomeAssistant) -> None:
    """Load the card in the browser once the frontend is set up."""
    url = f"{CARD_URL}?v={VERSION}"
    if "frontend" in hass.config.components:
        frontend.add_extra_js_url(hass, url)
        return

    @callback
    def _component_loaded(event: Event) -> None:
        if event.data.get("component") == "frontend":
            frontend.add_extra_js_url(hass, url)
            unsub()

    unsub = hass.bus.async_listen(EVENT_COMPONENT_LOADED, _component_loaded)


async def async_setup_entry(hass: HomeAssistant, entry: RadiationConfigEntry) -> bool:
    coordinator = RadiationCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    _async_remove_stale_devices(hass, entry, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RadiationConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


@callback
def _async_remove_stale_devices(
    hass: HomeAssistant, entry: RadiationConfigEntry, coordinator: RadiationCoordinator
) -> None:
    """Drop the devices of probes that were removed in the options."""
    registry = dr.async_get(hass)
    wanted = {*coordinator.station_ids, OVERVIEW_ID}
    for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
        ids = {ident for domain, ident in device.identifiers if domain == DOMAIN}
        if not ids & wanted:
            registry.async_remove_device(device.id)


async def _async_reload(hass: HomeAssistant, entry: RadiationConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
