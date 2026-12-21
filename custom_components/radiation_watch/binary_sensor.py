"""On while a chosen probe is at or above the first threshold."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import LEVEL_NORMAL
from .coordinator import RadiationCoordinator
from .entity import OverviewEntity, RadiationEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: RadiationCoordinator = entry.runtime_data
    async_add_entities(
        [*(ElevatedSensor(coordinator, sid) for sid in coordinator.station_ids), AnyElevatedSensor(coordinator)]
    )


class ElevatedSensor(RadiationEntity, BinarySensorEntity):
    """For automations: turns on from the level "elevated" upwards."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: RadiationCoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "elevated")

    @property
    def is_on(self) -> bool | None:
        station = self.station
        level = self.coordinator.thresholds.level(station.value if station else None)
        return None if level is None else level != LEVEL_NORMAL


class AnyElevatedSensor(OverviewEntity, BinarySensorEntity):
    """For one automation: on while any chosen probe is at "elevated" or above."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, coordinator: RadiationCoordinator) -> None:
        super().__init__(coordinator, "any_elevated")

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.highest_chosen() is not None

    @property
    def is_on(self) -> bool | None:
        station = self.coordinator.highest_chosen()
        level = self.coordinator.thresholds.level(station.value if station else None)
        return None if level is None else level != LEVEL_NORMAL
