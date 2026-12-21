"""Base entity: one device per probe."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Station
from .const import ATTRIBUTION, DOMAIN, OVERVIEW_ID, VERSION
from .coordinator import RadiationCoordinator


class RadiationEntity(CoordinatorEntity[RadiationCoordinator]):
    """Belongs to the device of its probe."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator: RadiationCoordinator, station_id: str, key: str) -> None:
        super().__init__(coordinator)
        self.station_id = station_id
        self._attr_unique_id = f"{station_id}_{key}"
        self._attr_translation_key = key
        station = coordinator.data.get(station_id)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, station_id)},
            name=f"ODL {station.name}" if station else f"ODL {station_id}",
            manufacturer="Bundesamt für Strahlenschutz",
            model="ODL probe",
            model_id=station_id,
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://odlinfo.bfs.de/",
        )

    @property
    def station(self) -> Station | None:
        return self.coordinator.data.get(self.station_id) if self.coordinator.data else None

    @property
    def available(self) -> bool:
        station = self.station
        return super().available and station is not None and station.active


class OverviewEntity(CoordinatorEntity[RadiationCoordinator]):
    """Belongs to the overview device: summary of the chosen probes and of Germany."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator: RadiationCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{OVERVIEW_ID}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, OVERVIEW_ID)},
            translation_key=OVERVIEW_ID,
            manufacturer="Bundesamt für Strahlenschutz",
            model="ODL network",
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://odlinfo.bfs.de/",
        )
