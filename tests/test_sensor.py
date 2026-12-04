"""Entities of the chosen probes."""

from datetime import timedelta

from freezegun.api import FrozenDateTimeFactory

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.radiation_watch.api import BfsError
from custom_components.radiation_watch.const import DOMAIN


async def _setup(hass: HomeAssistant, stations: list[str], **options) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, title="Radiation Watch", options={"stations": stations, **options}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_normal_probe(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0001"])
    dose = hass.states.get("sensor.odl_baunatal_dose_rate")
    assert dose.state == "0.122"
    assert dose.attributes["unit_of_measurement"] == "μSv/h"
    assert dose.attributes["state_class"] == "measurement"
    assert dose.attributes["cosmic"] == 0.045
    assert dose.attributes["terrestrial"] == 0.077
    assert dose.attributes["validated"] is True
    assert dose.attributes["measurement_end"] == "2026-12-04T19:00:00+00:00"
    assert dose.attributes["distance"] == 7.3
    assert "Bundesamt für Strahlenschutz" in dose.attributes["attribution"]

    assert hass.states.get("sensor.odl_baunatal_level").state == "normal"
    assert hass.states.get("binary_sensor.odl_baunatal_elevated").state == "off"


async def test_elevated_probe_and_custom_thresholds(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0002", "DEZ0004"], elevated=0.2, high=0.3, alert=1.5)
    assert hass.states.get("sensor.odl_zierenberg_level").state == "high"
    assert hass.states.get("binary_sensor.odl_zierenberg_elevated").state == "on"
    assert hass.states.get("sensor.odl_berlin_level").state == "high"


async def test_defect_probe_is_unavailable(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0003"])
    for entity_id in (
        "sensor.odl_kassel_dose_rate",
        "sensor.odl_kassel_level",
        "binary_sensor.odl_kassel_elevated",
    ):
        assert hass.states.get(entity_id).state == STATE_UNAVAILABLE


async def test_outage_makes_entities_unavailable(
    hass: HomeAssistant, bfs, freezer: FrozenDateTimeFactory
) -> None:
    await _setup(hass, ["DEZ0001"])
    bfs.side_effect = BfsError("down")
    freezer.tick(timedelta(minutes=11))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.odl_baunatal_dose_rate").state == STATE_UNAVAILABLE

    bfs.side_effect = None
    freezer.tick(timedelta(minutes=11))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.odl_baunatal_dose_rate").state == "0.122"


async def test_setup_retries_when_bfs_is_down(hass: HomeAssistant, bfs) -> None:
    bfs.side_effect = BfsError("down")
    entry = MockConfigEntry(domain=DOMAIN, options={"stations": ["DEZ0001"]})
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state.name == "SETUP_RETRY"
