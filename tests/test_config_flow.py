"""Setting up and changing Radiation Watch."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.radiation_watch.api import BfsError
from custom_components.radiation_watch.const import DOMAIN

THRESHOLDS = {"elevated": 0.2, "high": 0.5, "alert": 1.0}


async def test_user_flow_preselects_nearest_active(hass: HomeAssistant, bfs) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    schema = result["data_schema"].schema
    field = next(k for k in schema if k == "stations")
    # Kassel itself is nearer but defect, so Baunatal is suggested.
    assert field.default() == ["DEZ0001"]
    labels = [o["label"] for o in schema[field].config["options"]]
    assert labels[0].startswith("Kassel (34117)")
    assert labels[-1].startswith("Berlin (10115)")

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"stations": ["DEZ0001", "DEZ0002"], **THRESHOLDS}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Radiation Watch"
    assert result["options"] == {"stations": ["DEZ0001", "DEZ0002"], **THRESHOLDS}


async def test_user_flow_errors(hass: HomeAssistant, bfs) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"stations": [], **THRESHOLDS}
    )
    assert result["errors"] == {"stations": "no_station"}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {"stations": ["DEZ0001"], "elevated": 0.5, "high": 0.4, "alert": 1.0},
    )
    assert result["errors"] == {"base": "thresholds_order"}


async def test_user_flow_cannot_connect(hass: HomeAssistant, bfs) -> None:
    bfs.side_effect = BfsError("down")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "cannot_connect"


async def test_single_instance(hass: HomeAssistant, bfs) -> None:
    MockConfigEntry(domain=DOMAIN, options={"stations": ["DEZ0001"]}).add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "single_instance_allowed"


async def test_options_flow_changes_probes(hass: HomeAssistant, bfs) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN, title="Radiation Watch", options={"stations": ["DEZ0001", "DEZ0002"], **THRESHOLDS}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    devices = dr.async_get(hass)
    # two probes plus the overview device
    assert len(dr.async_entries_for_config_entry(devices, entry.entry_id)) == 3

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"stations": ["DEZ0002"], "elevated": 0.25, "high": 0.5, "alert": 1.0}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()

    assert entry.options["stations"] == ["DEZ0002"]
    remaining = dr.async_entries_for_config_entry(devices, entry.entry_id)
    probes = [d for d in remaining if (DOMAIN, "overview") not in d.identifiers]
    assert [d.name for d in probes] == ["ODL Zierenberg"]
    assert len(remaining) == 2
    assert hass.states.get("sensor.odl_baunatal_dose_rate") is None or (
        hass.states.get("sensor.odl_baunatal_dose_rate").state == "unavailable"
    )
    assert hass.states.get("sensor.odl_zierenberg_level").state == "elevated"
