"""Asteroid and comet counts for each release."""

import pytest

from gaia_export.release import DR1, DR2, DR3, DR4, UnmappedExtract
from gaia_export.solar_system import solar_system_queries, solar_system_rows


def test_dr4_counts_asteroids_and_comets_by_type() -> None:
    queries = solar_system_queries(DR4)
    assert list(queries) == ["asteroids", "comets"]
    assert "gaiadr4.sso_source WHERE type IN (3, 5)" in queries["asteroids"]
    assert queries["comets"].endswith("WHERE type = 4")


def test_dr3_leaves_out_natural_satellites() -> None:
    query = solar_system_queries(DR3)["asteroids"]
    assert "gaiadr3.sso_source" in query
    assert "number_mp > 0" in query


def test_dr2_counts_every_object() -> None:
    assert solar_system_queries(DR2) == {
        "asteroids": "SELECT COUNT(*) AS n FROM gaiadr2.sso_source"
    }


def test_dr1_has_no_solar_system_objects() -> None:
    with pytest.raises(UnmappedExtract):
        solar_system_queries(DR1)


def test_rows_skip_empty_counts() -> None:
    rows = solar_system_rows({"asteroids": 14_099, "comets": 0})
    assert [row["id"] for row in rows] == ["asteroids"]
    assert rows[0]["count"] == 14_099
