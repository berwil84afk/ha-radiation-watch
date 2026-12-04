"""Keeps the latest values of all probes; the sensors and the map share them."""

from __future__ import annotations

import logging
from datetime import datetime

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import BfsClient, BfsError, Station
from .const import CONF_STATIONS, DOMAIN, UPDATE_INTERVAL
from .thresholds import Thresholds

_LOGGER = logging.getLogger(__name__)


class RadiationCoordinator(DataUpdateCoordinator[dict[str, Station]]):
    """One request every ten minutes for all probes in Germany."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = BfsClient(async_get_clientsession(hass))
        options = {**entry.data, **entry.options}
        self.station_ids: list[str] = list(options.get(CONF_STATIONS, []))
        self.thresholds = Thresholds.from_options(options)
        self.fetched_at: datetime | None = None

    async def _async_update_data(self) -> dict[str, Station]:
        try:
            data = await self.client.async_fetch()
        except BfsError as err:
            raise UpdateFailed(str(err)) from err
        self.fetched_at = dt_util.utcnow()
        return data
