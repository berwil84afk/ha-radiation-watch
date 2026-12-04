"""Fixtures for Radiation Watch tests."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from homeassistant.core import HomeAssistant

from custom_components.radiation_watch.api import parse

FETCH = "custom_components.radiation_watch.api.BfsClient.async_fetch"
PAYLOAD = json.loads((Path(__file__).parent / "fixtures" / "latest.json").read_text("utf-8"))


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable loading custom integrations in all tests."""
    return


@pytest.fixture(autouse=True)
async def home(hass: HomeAssistant) -> None:
    """Home in Kassel, so the fixture probes are near."""
    await hass.config.async_update(latitude=51.31, longitude=9.48)


@pytest.fixture
def stations():
    return parse(PAYLOAD)


@pytest.fixture
def bfs(stations):
    """Patch the BfS request; set .side_effect to BfsError to simulate an outage."""
    with patch(FETCH, return_value=stations) as mock:
        yield mock

