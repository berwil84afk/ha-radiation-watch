"""Overview device: summary of the chosen probes and the highest value in Germany."""

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.radiation_watch.const import DOMAIN

HIGHEST = "sensor.odl_overview_highest_dose_rate"
LEVEL = "sensor.odl_overview_highest_level"
ANY = "binary_sensor.odl_overview_any_elevated"
GERMANY = "sensor.odl_overview_highest_dose_rate_in_germany"


async def _setup(hass: HomeAssistant, stations: list[str], **options) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN, title="Radiation Watch", options={"stations": stations, **options}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_highest_of_chosen_probes(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0001", "DEZ0002"])
    highest = hass.states.get(HIGHEST)
    assert highest.state == "0.31"
    assert highest.attributes["unit_of_measurement"] == "μSv/h"
    assert highest.attributes["station_name"].startswith("Zierenberg")
    assert highest.attributes["active_probes"] == 2
    assert highest.attributes["chosen_probes"] == 2
    assert hass.states.get(LEVEL).state == "elevated"
    assert hass.states.get(ANY).state == "on"


async def test_single_probe_and_normal(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0001"])
    assert hass.states.get(HIGHEST).state == "0.122"
    assert hass.states.get(LEVEL).state == "normal"
    assert hass.states.get(ANY).state == "off"


async def test_defect_probe_does_not_count(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0001", "DEZ0003"])
    highest = hass.states.get(HIGHEST)
    assert highest.state == "0.122"
    assert highest.attributes["active_probes"] == 1
    assert highest.attributes["chosen_probes"] == 2


async def test_only_defect_probes_unavailable(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0003"])
    for entity_id in (HIGHEST, LEVEL, ANY):
        assert hass.states.get(entity_id).state == STATE_UNAVAILABLE
    # Germany does not depend on the chosen probes
    assert hass.states.get(GERMANY).state == "0.31"


async def test_germany_ignores_defect_and_test_probes(hass: HomeAssistant, bfs) -> None:
    await _setup(hass, ["DEZ0001"])
    germany = hass.states.get(GERMANY)
    # Berlin (1.2) is a test probe, Kassel is defect: only Baunatal and Zierenberg count
    assert germany.state == "0.31"
    assert germany.attributes["station_name"].startswith("Zierenberg")
    assert germany.attributes["median"] == 0.216
    assert germany.attributes["probes"] == 2
    assert "level" not in germany.attributes


async def test_overview_device_kept_on_reload(hass: HomeAssistant, bfs) -> None:
    entry = await _setup(hass, ["DEZ0001", "DEZ0002"])
    hass.config_entries.async_update_entry(entry, options={"stations": ["DEZ0001"]})
    await hass.async_block_till_done()
    registry = dr.async_get(hass)
    idents = [d.identifiers for d in dr.async_entries_for_config_entry(registry, entry.entry_id)]
    assert {(DOMAIN, "overview")} in idents
    assert {(DOMAIN, "DEZ0002")} not in idents
    assert hass.states.get(HIGHEST).state == "0.122"
