"""Data for the map card."""

from homeassistant.core import HomeAssistant

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.radiation_watch.const import CARD_URL, DOMAIN


async def test_map_payload(hass: HomeAssistant, hass_ws_client, bfs) -> None:
    entry = MockConfigEntry(domain=DOMAIN, options={"stations": ["DEZ0001"], "elevated": 0.15})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/map"})
    msg = await client.receive_json()
    assert msg["success"]
    result = msg["result"]
    assert result["thresholds"] == {"elevated": 0.15, "high": 0.5, "alert": 1.0}
    assert result["own"] == {"DEZ0001": "sensor.odl_baunatal_dose_rate"}
    assert result["ok"] is True
    assert len(result["stations"]) == 4
    baunatal = next(s for s in result["stations"] if s["id"] == "DEZ0001")
    assert baunatal == {
        "id": "DEZ0001", "n": "Baunatal", "p": "34225", "la": 51.33, "lo": 9.38,
        "v": 0.122, "c": 0.045, "t": 0.077, "a": True, "st": "in Betrieb",
        "s": "2026-12-04T18:00:00+00:00", "e": "2026-12-04T19:00:00+00:00",
        "h": 240, "ok": True,
    }
    defect = next(s for s in result["stations"] if s["id"] == "DEZ0003")
    assert defect["a"] is False


async def test_map_without_entry(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/map"})
    msg = await client.receive_json()
    assert not msg["success"]
    assert msg["error"]["code"] == "not_loaded"


async def test_card_is_served(hass: HomeAssistant, hass_client) -> None:
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, DOMAIN, {})
    client = await hass_client()
    resp = await client.get(CARD_URL)
    assert resp.status == 200
    assert "radiation-map-card" in await resp.text()
    resp = await client.get(f"/{DOMAIN}/static/leaflet.js")
    assert resp.status == 200
