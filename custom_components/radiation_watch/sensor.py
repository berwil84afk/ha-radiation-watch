"""Dose rate and level of each chosen probe."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import LEVELS, UNIT
from .coordinator import RadiationCoordinator
from .entity import RadiationEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: RadiationCoordinator = entry.runtime_data
    entities: list[SensorEntity] = []
    for station_id in coordinator.station_ids:
        entities.append(DoseRateSensor(coordinator, station_id))
        entities.append(LevelSensor(coordinator, station_id))
    async_add_entities(entities)


class DoseRateSensor(RadiationEntity, SensorEntity):
    """Ambient gamma dose rate, latest hourly mean."""

    _attr_native_unit_of_measurement = UNIT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator: RadiationCoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "dose_rate")

    @property
    def native_value(self) -> float | None:
        station = self.station
        return station.value if station else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        station = self.station
        if station is None:
            return None
        hass = self.coordinator.hass
        return {
            "cosmic": station.cosmic,
            "terrestrial": station.terrestrial,
            "measurement_start": station.start.isoformat() if station.start else None,
            "measurement_end": station.end.isoformat() if station.end else None,
            "validated": station.validated,
            "station_id": station.id,
            "station_status": station.status_text,
            "height": station.height,
            "distance": round(
                station.distance_to(hass.config.latitude, hass.config.longitude), 1
            ),
            "latitude": station.latitude,
            "longitude": station.longitude,
        }


class LevelSensor(RadiationEntity, SensorEntity):
    """Normal, elevated, high or alert by the thresholds of the entry."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = LEVELS

    def __init__(self, coordinator: RadiationCoordinator, station_id: str) -> None:
        super().__init__(coordinator, station_id, "level")

    @property
    def native_value(self) -> str | None:
        station = self.station
        return self.coordinator.thresholds.level(station.value if station else None)
