"""Thresholds and the level of a value."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .const import (
    CONF_ALERT,
    CONF_ELEVATED,
    CONF_HIGH,
    DEFAULT_THRESHOLDS,
    LEVEL_ALERT,
    LEVEL_ELEVATED,
    LEVEL_HIGH,
    LEVEL_NORMAL,
)


@dataclass(frozen=True, slots=True)
class Thresholds:
    """Start of each level in µSv/h."""

    elevated: float
    high: float
    alert: float

    @classmethod
    def from_options(cls, options: Mapping[str, Any]) -> Thresholds:
        return cls(
            elevated=float(options.get(CONF_ELEVATED, DEFAULT_THRESHOLDS[CONF_ELEVATED])),
            high=float(options.get(CONF_HIGH, DEFAULT_THRESHOLDS[CONF_HIGH])),
            alert=float(options.get(CONF_ALERT, DEFAULT_THRESHOLDS[CONF_ALERT])),
        )

    @property
    def valid(self) -> bool:
        return 0 < self.elevated < self.high < self.alert

    def level(self, value: float | None) -> str | None:
        if value is None:
            return None
        if value >= self.alert:
            return LEVEL_ALERT
        if value >= self.high:
            return LEVEL_HIGH
        if value >= self.elevated:
            return LEVEL_ELEVATED
        return LEVEL_NORMAL

    def as_dict(self) -> dict[str, float]:
        return {CONF_ELEVATED: self.elevated, CONF_HIGH: self.high, CONF_ALERT: self.alert}
