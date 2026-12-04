"""Set up Radiation Watch: pick probes near home and set the thresholds."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import BfsClient, BfsError, Station
from .const import (
    CONF_ALERT,
    CONF_ELEVATED,
    CONF_HIGH,
    CONF_STATIONS,
    DEFAULT_THRESHOLDS,
    DOMAIN,
    UNIT,
)
from .thresholds import Thresholds

TITLE = "Radiation Watch"


def _by_distance(hass: HomeAssistant, stations: dict[str, Station]) -> list[tuple[Station, float]]:
    lat, lon = hass.config.latitude, hass.config.longitude
    return sorted(
        ((s, s.distance_to(lat, lon)) for s in stations.values()),
        key=lambda item: item[1],
    )


def _station_selector(hass: HomeAssistant, stations: dict[str, Station]) -> SelectSelector:
    options = [
        SelectOptionDict(value=s.id, label=f"{s.label} · {dist:.0f} km")
        for s, dist in _by_distance(hass, stations)
    ]
    return SelectSelector(
        SelectSelectorConfig(options=options, multiple=True, mode=SelectSelectorMode.DROPDOWN)
    )


def _threshold_selector() -> NumberSelector:
    return NumberSelector(
        NumberSelectorConfig(
            min=0.01, max=100, step=0.01, mode=NumberSelectorMode.BOX, unit_of_measurement=UNIT
        )
    )


def _schema(
    hass: HomeAssistant, stations: dict[str, Station], values: dict[str, Any]
) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_STATIONS, default=values[CONF_STATIONS]): _station_selector(
                hass, stations
            ),
            vol.Required(CONF_ELEVATED, default=values[CONF_ELEVATED]): _threshold_selector(),
            vol.Required(CONF_HIGH, default=values[CONF_HIGH]): _threshold_selector(),
            vol.Required(CONF_ALERT, default=values[CONF_ALERT]): _threshold_selector(),
        }
    )


def _validate(user_input: dict[str, Any], stations: dict[str, Station]) -> dict[str, str]:
    errors: dict[str, str] = {}
    chosen = [s for s in user_input.get(CONF_STATIONS, []) if s in stations]
    if not chosen:
        errors[CONF_STATIONS] = "no_station"
    if not Thresholds.from_options(user_input).valid:
        errors["base"] = "thresholds_order"
    return errors


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    return {
        CONF_STATIONS: list(dict.fromkeys(user_input[CONF_STATIONS])),
        **Thresholds.from_options(user_input).as_dict(),
    }


class RadiationWatchConfigFlow(ConfigFlow, domain=DOMAIN):
    """One entry holds all chosen probes."""

    VERSION = 1

    def __init__(self) -> None:
        self._stations: dict[str, Station] | None = None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if self._stations is None:
            try:
                self._stations = await BfsClient(async_get_clientsession(self.hass)).async_fetch()
            except BfsError:
                return self.async_abort(reason="cannot_connect")

        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input, self._stations)
            if not errors:
                return self.async_create_entry(title=TITLE, data={}, options=_clean(user_input))

        nearest = next(
            (s.id for s, _ in _by_distance(self.hass, self._stations) if s.active), None
        )
        values = user_input or {
            CONF_STATIONS: [nearest] if nearest else [],
            **DEFAULT_THRESHOLDS,
        }
        return self.async_show_form(
            step_id="user", data_schema=_schema(self.hass, self._stations, values), errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return RadiationWatchOptionsFlow()


class RadiationWatchOptionsFlow(OptionsFlow):
    """Change the probes and thresholds later."""

    def __init__(self) -> None:
        self._stations: dict[str, Station] | None = None

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self._stations is None:
            entry = self.config_entry
            if entry.state is ConfigEntryState.LOADED and entry.runtime_data.data:
                self._stations = entry.runtime_data.data
            else:
                try:
                    self._stations = await BfsClient(
                        async_get_clientsession(self.hass)
                    ).async_fetch()
                except BfsError:
                    return self.async_abort(reason="cannot_connect")

        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input, self._stations)
            if not errors:
                return self.async_create_entry(data=_clean(user_input))

        current = {**self.config_entry.data, **self.config_entry.options}
        values = user_input or {
            CONF_STATIONS: [s for s in current.get(CONF_STATIONS, []) if s in self._stations],
            **Thresholds.from_options(current).as_dict(),
        }
        return self.async_show_form(
            step_id="init", data_schema=_schema(self.hass, self._stations, values), errors=errors
        )
