"""Parsing the BfS answer."""

import pytest

from custom_components.radiation_watch.api import BfsError, parse

from .conftest import PAYLOAD


def test_parse_skips_broken_features() -> None:
    stations = parse(PAYLOAD)
    assert set(stations) == {"DEZ0001", "DEZ0002", "DEZ0003", "DEZ0004"}


def test_station_fields() -> None:
    s = parse(PAYLOAD)["DEZ0001"]
    assert s.name == "Baunatal"
    assert s.label == "Baunatal (34225)"
    assert (s.latitude, s.longitude) == (51.33, 9.38)
    assert s.value == 0.122
    assert s.cosmic == 0.045
    assert s.terrestrial == 0.077
    assert s.height == 240
    assert s.validated is True
    assert s.end.isoformat() == "2026-12-04T19:00:00+00:00"
    assert s.active


def test_defect_and_test_mode() -> None:
    stations = parse(PAYLOAD)
    assert not stations["DEZ0003"].active
    assert stations["DEZ0003"].start is None
    # Probes in test mode still deliver values.
    assert stations["DEZ0004"].active


def test_distance() -> None:
    berlin = parse(PAYLOAD)["DEZ0004"]
    assert 300 < berlin.distance_to(51.31, 9.48) < 320


@pytest.mark.parametrize("payload", [None, [], {"features": "x"}, {"features": []}])
def test_parse_rejects_bad_answers(payload) -> None:
    with pytest.raises(BfsError):
        parse(payload)
