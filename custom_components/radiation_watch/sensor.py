"""Dose rate and level of each chosen probe."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import LEVELS, UNIT
from .coordinator import RadiationCoordinator
from .entity import OverviewEntity, RadiationEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: RadiationCoordinator = entry.runtime_data
    entities: list[SensorEntity] = []
    for station_id in coordinator.station_ids:
        entities.append(DoseRateSensor(coordinator, station_id))
        entities.append(LevelSensor(coordinator, station_id))
    entities += [
        HighestDoseRateSensor(coordinator),
        HighestLevelSensor(coordinator),
        GermanyHighestSensor(coordinator),
    ]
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


def _distance(coordinator: RadiationCoordinator, station) -> float:
    hass = coordinator.hass
    return round(station.distance_to(hass.config.latitude, hass.config.longitude), 1)


class HighestDoseRateSensor(OverviewEntity, SensorEntity):
    """Highest dose rate of the chosen probes."""

    _attr_native_unit_of_measurement = UNIT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator: RadiationCoordinator) -> None:
        super().__init__(coordinator, "highest_dose_rate")

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.highest_chosen() is not None

    @property
    def native_value(self) -> float | None:
        station = self.coordinator.highest_chosen()
        return station.value if station else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        station = self.coordinator.highest_chosen()
        if station is None:
            return None
        return {
            "station_name": station.label,
            "station_id": station.id,
            "distance": _distance(self.coordinator, station),
            "active_probes": len(self.coordinator.chosen_active()),
            "chosen_probes": len(self.coordinator.station_ids),
        }


class HighestLevelSensor(OverviewEntity, SensorEntity):
    """Highest level of the chosen probes."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = LEVELS

    def __init__(self, coordinator: RadiationCoordinator) -> None:
        super().__init__(coordinator, "highest_level")

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.highest_chosen() is not None

    @property
    def native_value(self) -> str | None:
        station = self.coordinator.highest_chosen()
        return self.coordinator.thresholds.level(station.value if station else None)


class GermanyHighestSensor(OverviewEntity, SensorEntity):
    """Highest value of all probes in Germany, for information only.

    No level on purpose: some probes on granite ground are always above the first threshold.
    """

    _attr_native_unit_of_measurement = UNIT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator: RadiationCoordinator) -> None:
        super().__init__(coordinator, "germany_highest")

    def _highest(self):
        return max(self.coordinator.germany_regular(), key=lambda s: s.value, default=None)

    @property
    def available(self) -> bool:
        return super().available and self._highest() is not None

    @property
    def native_value(self) -> float | None:
        station = self._highest()
        return station.value if station else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        stations = self.coordinator.germany_regular()
        station = self._highest()
        if station is None:
            return None
        values = sorted(s.value for s in stations)
        n = len(values)
        median = values[n // 2] if n % 2 else (values[n // 2 - 1] + values[n // 2]) / 2
        return {
            "station_name": station.label,
            "station_id": station.id,
            "distance": _distance(self.coordinator, station),
            "median": round(median, 3),
            "probes": n,
        }
