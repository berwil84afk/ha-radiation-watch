"""Levels by thresholds."""

import pytest

from custom_components.radiation_watch.thresholds import Thresholds


@pytest.mark.parametrize(
    ("value", "level"),
    [
        (None, None),
        (0.0, "normal"),
        (0.199, "normal"),
        (0.2, "elevated"),
        (0.499, "elevated"),
        (0.5, "high"),
        (1.0, "alert"),
        (25.0, "alert"),
    ],
)
def test_default_levels(value, level) -> None:
    assert Thresholds.from_options({}).level(value) == level


def test_custom_and_validity() -> None:
    th = Thresholds.from_options({"elevated": 0.15, "high": 0.3, "alert": 0.6})
    assert th.level(0.16) == "elevated"
    assert th.valid
    assert not Thresholds.from_options({"elevated": 0.5, "high": 0.3, "alert": 1}).valid
    assert not Thresholds.from_options({"elevated": 0, "high": 0.3, "alert": 1}).valid
