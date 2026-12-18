"""Random galaxy sample for the site's 3D map."""

import json
from pathlib import Path

import numpy as np

from gaia_export.galaxy_space3d import (
    FIELDS,
    galaxy_space3d_totals,
    sample_rows,
    write_galaxy_space3d,
)
from gaia_export.release import DR4


def _columns(count: int) -> dict[str, np.ndarray]:
    values = np.arange(count, dtype=float)
    columns = {name: values * 1.23456 for name in FIELDS if name != "source_id"}
    columns["source_id"] = np.array([str(10**18 + i) for i in range(count)])
    return columns


def test_sample_is_reproducible_and_keeps_order() -> None:
    columns = _columns(1_000)
    first = sample_rows(columns, size=100, seed=1)
    second = sample_rows(columns, size=100, seed=1)
    assert len(first["source_id"]) == 100
    assert list(first["source_id"]) == list(second["source_id"])
    assert np.all(np.diff(first["x_mpc"]) > 0)
    assert len(set(first["source_id"])) == 100


def test_small_table_is_kept_whole() -> None:
    columns = _columns(10)
    assert list(sample_rows(columns, size=100)["source_id"]) == list(
        columns["source_id"]
    )


def test_written_file_rounds_and_counts(tmp_path: Path) -> None:
    path = tmp_path / "galaxy_space3d.json"
    assert write_galaxy_space3d(path, _columns(3), total=42, release=DR4) == 3
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert payload["release"] == "Gaia DR4"
    assert [field["name"] for field in payload["fields"]] == list(FIELDS)
    assert payload["columns"]["x_mpc"][1] == 1.2
    assert payload["columns"]["redshift"][1] == 1.235
    assert payload["columns"]["source_id"][0] == str(10**18)
    assert galaxy_space3d_totals(path) == (3, 42)
    assert galaxy_space3d_totals(tmp_path / "missing.json") == (0, 0)
