"""Dormant black holes from gaiadr4.bh_two_body_orbit."""

import pytest

from gaia_export.black_holes import (
    black_hole_query,
    black_hole_record,
    confirmed_count_query,
    distance_ly,
)
from gaia_export.release import DR3, UnmappedExtract


def test_query_keeps_confirmed_and_standing_candidates() -> None:
    query = black_hole_query()
    assert "gaiadr4.bh_two_body_orbit" in query
    assert "confidence_level IN (1, 2)" in query
    assert "refute_reason IS NULL" in query
    assert "confidence_level = 1" in confirmed_count_query()


def test_dr3_has_no_black_hole_table() -> None:
    with pytest.raises(UnmappedExtract):
        black_hole_query(DR3)


def test_distance_from_parallax() -> None:
    assert distance_ly(5.0) == pytest.approx(652.3, rel=1e-3)
    assert distance_ly(None) is None
    assert distance_ly(-0.2) is None


def test_record_names_and_status() -> None:
    row = {
        "source_id": 123,
        "gaia_black_hole_name": "Gaia-BH21",
        "confidence_level": 1,
        "m2": 10.2,
        "parallax": 4.96,
        "period": 172.8,
    }
    record = black_hole_record(row)
    assert record["name"] == "Gaia BH21"
    assert record["status"] == "confirmed"
    candidate = black_hole_record(
        {**row, "gaia_black_hole_name": None, "confidence_level": 2}
    )
    assert candidate["status"] == "candidate"
    assert candidate["name"] == ""


def test_dr3_discoveries_and_shared_axis() -> None:
    from gaia_export.black_holes import axis_bounds, dr3_black_holes

    found = dr3_black_holes()
    assert [r["name"] for r in found] == ["Gaia BH1", "Gaia BH2"]
    assert found[0]["mass_msun"] == 9.62
    assert found[0]["distance_ly"] == pytest.approx(1565.6, rel=1e-3)
    records = [
        {"mass_msun": 9.0, "distance_ly": 1500.0},
        {"mass_msun": 37.4, "distance_ly": 10000.0},
        {"mass_msun": None, "distance_ly": 20000.0},
    ]
    assert axis_bounds(records) == {
        "distance_ly": [1500.0, 10000.0],
        "mass_msun": [9.0, 37.4],
    }
