"""Client for the open data service of the Bundesamt für Strahlenschutz (BfS)."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime
from math import asin, cos, radians, sin, sqrt
from typing import Any

import aiohttp

from .const import BFS_URL

STATUS_ACTIVE = 1
STATUS_DEFECT = 2
STATUS_TEST = 3


class BfsError(Exception):
    """The BfS service could not be reached or sent something unexpected."""


@dataclass(frozen=True, slots=True)
class Station:
    """One probe of the ODL network with its latest hourly value."""

    id: str
    name: str
    postcode: str
    latitude: float
    longitude: float
    status: int
    status_text: str
    height: int | None
    value: float | None
    cosmic: float | None
    terrestrial: float | None
    start: datetime | None
    end: datetime | None
    validated: bool

    @property
    def active(self) -> bool:
        """True if the probe delivers a value; defect probes never count."""
        return self.status != STATUS_DEFECT and self.value is not None

    @property
    def label(self) -> str:
        return f"{self.name} ({self.postcode})" if self.postcode else self.name

    def distance_to(self, latitude: float, longitude: float) -> float:
        """Great-circle distance in km."""
        lat1, lat2 = radians(self.latitude), radians(latitude)
        d_lat = lat2 - lat1
        d_lon = radians(longitude - self.longitude)
        a = sin(d_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(d_lon / 2) ** 2
        return 2 * 6371.0 * asin(sqrt(a))

    @classmethod
    def from_feature(cls, feature: dict[str, Any]) -> Station:
        props = feature["properties"]
        lon, lat = feature["geometry"]["coordinates"][:2]
        return cls(
            id=str(props["id"]),
            name=str(props.get("name") or props["id"]),
            postcode=str(props.get("plz") or ""),
            latitude=float(lat),
            longitude=float(lon),
            status=int(props.get("site_status") or 0),
            status_text=str(props.get("site_status_text") or ""),
            height=_int(props.get("height_above_sea")),
            value=_float(props.get("value")),
            cosmic=_float(props.get("value_cosmic")),
            terrestrial=_float(props.get("value_terrestrial")),
            start=_time(props.get("start_measure")),
            end=_time(props.get("end_measure")),
            validated=props.get("validated") == 1,
        )


def _float(value: Any) -> float | None:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def _int(value: Any) -> int | None:
    try:
        return None if value is None else int(value)
    except (TypeError, ValueError):
        return None


def _time(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def parse(payload: Any) -> dict[str, Station]:
    """Stations of a GeoJSON answer by id; broken features are skipped."""
    if not isinstance(payload, dict) or not isinstance(payload.get("features"), list):
        raise BfsError("Unexpected answer from the BfS service")
    stations: dict[str, Station] = {}
    for feature in payload["features"]:
        try:
            station = Station.from_feature(feature)
        except (KeyError, TypeError, ValueError, IndexError):
            continue
        stations[station.id] = station
    if not stations:
        raise BfsError("The BfS service returned no stations")
    return stations


class BfsClient:
    """Fetches the latest hourly values of all probes in one request."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session

    async def async_fetch(self) -> dict[str, Station]:
        try:
            async with asyncio.timeout(30):
                async with self._session.get(BFS_URL) as resp:
                    resp.raise_for_status()
                    payload = await resp.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise BfsError(f"BfS service not reachable: {err}") from err
        return parse(payload)
