"""Galaxy candidates placed in 3D for data.gouv.fr."""

import csv
import math
from pathlib import Path

import numpy as np
import pytest

from gaia_export.galaxies_3d import (
    CHUNK_SHIFT,
    CHUNKS,
    COLUMNS,
    build_rows,
    concatenate,
    distance_table,
    galaxies_3d_query,
    heliocentric_xyz,
    read_chunk,
    write_csv,
)
from gaia_export.galaxy_distances import light_travel_gly
from gaia_export.release import DR2, DR3, DR4, UnmappedExtract


def test_chunks_cover_every_source_id_once() -> None:
    first = galaxies_3d_query(0)
    last = galaxies_3d_query(CHUNKS - 1)
    assert ">=" not in first
    assert f"c.source_id < {CHUNK_SHIFT}" in first
    assert f"c.source_id >= {(CHUNKS - 1) * CHUNK_SHIFT}" in last
    assert "c.source_id <" not in last
    middle = galaxies_3d_query(5)
    assert f">= {5 * CHUNK_SHIFT}" in middle
    assert f"< {6 * CHUNK_SHIFT}" in middle


def test_query_uses_the_release_schema() -> None:
    assert "gaiadr3.galaxy_candidates" in galaxies_3d_query(0, DR3)
    dr4 = galaxies_3d_query(0, DR4)
    assert "gaiadr4.galaxy_candidates" in dr4
    assert "gaiadr4.gaia_source" in dr4
    assert "gaiadr3." not in dr4


def test_query_refuses_unmapped_release_and_bad_chunk() -> None:
    with pytest.raises(UnmappedExtract):
        galaxies_3d_query(0, DR2)
    with pytest.raises(ValueError):
        galaxies_3d_query(CHUNKS)


def test_comoving_distance_matches_planck18() -> None:
    table = distance_table(1.0)
    assert table.comoving_mpc(np.array([1.0]))[0] == pytest.approx(3395.9, rel=1e-3)
    assert table.comoving_mpc(np.array([0.0]))[0] == 0.0


def test_light_travel_matches_the_site_histogram() -> None:
    table = distance_table(0.6)
    for redshift in (0.1, 0.3, 0.6):
        gly = table.light_travel_mpc(np.array([redshift]))[0] * 3.261563777e-3
        assert gly == pytest.approx(light_travel_gly(redshift), rel=2e-3)


def test_heliocentric_axes() -> None:
    x, y, z = heliocentric_xyz(
        np.array([0.0, 90.0, 0.0]), np.array([0.0, 0.0, 90.0]), np.array([10.0] * 3)
    )
    assert np.allclose(x, [10, 0, 0], atol=1e-9)
    assert np.allclose(y, [0, 10, 0], atol=1e-9)
    assert np.allclose(z, [0, 0, 10], atol=1e-9)


def _write_chunk(path: Path, rows: list[dict[str, str]]) -> None:
    names = [
        "source_id",
        "ra",
        "dec",
        "l",
        "b",
        "phot_g_mean_mag",
        "redshift_ugc",
        "redshift_ugc_lower",
        "redshift_ugc_upper",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)


def test_rows_drop_negative_redshift_and_sort_by_distance(tmp_path: Path) -> None:
    base = {"ra": "10", "dec": "20", "l": "0", "b": "0", "phot_g_mean_mag": "19"}
    _write_chunk(
        tmp_path / "a.csv",
        [
            {
                **base,
                "source_id": "5764607523034234881",
                "redshift_ugc": "0.2",
                "redshift_ugc_lower": "0.18",
                "redshift_ugc_upper": "0.22",
            },
            {
                **base,
                "source_id": "2",
                "redshift_ugc": "-0.01",
                "redshift_ugc_lower": "-0.02",
                "redshift_ugc_upper": "0",
            },
        ],
    )
    _write_chunk(
        tmp_path / "b.csv",
        [
            {
                **base,
                "source_id": "3",
                "redshift_ugc": "0.05",
                "redshift_ugc_lower": "-0.01",
                "redshift_ugc_upper": "",
            },
        ],
    )
    raw = concatenate(read_chunk(tmp_path / name) for name in ("a.csv", "b.csv"))
    columns, skipped = build_rows(raw)

    assert skipped == 1
    assert list(columns["source_id"]) == ["3", "5764607523034234881"]
    assert columns["comoving_distance_lower_mpc"][0] == 0.0
    assert math.isnan(columns["comoving_distance_upper_mpc"][0])
    assert columns["x_mpc"][1] == pytest.approx(columns["comoving_distance_mpc"][1])

    out = tmp_path / "out.csv"
    assert write_csv(out, columns) == 2
    with out.open(encoding="utf-8") as handle:
        written = list(csv.DictReader(handle))
    assert tuple(written[0]) == COLUMNS
    assert written[1]["source_id"] == "5764607523034234881"
    assert written[0]["comoving_distance_upper_mpc"] == ""
    assert written[0]["y_mpc"] == "0.0"
