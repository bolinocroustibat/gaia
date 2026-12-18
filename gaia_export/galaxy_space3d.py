"""Random sample of galaxies with a redshift, for the site's 3D map.

Built from the archive chunks cached by ``gaia_export.galaxies_3d``, so the
data.gouv.fr files and the map share one query.
"""

import json
from pathlib import Path
from typing import Any

import numpy as np

from gaia_export.columnar import field_specs, write_columnar_json
from gaia_export.constants import CREDIT, LICENSE_ID, LICENSE_URL
from gaia_export.galaxies_3d import build_rows, concatenate, fetch_chunks, read_chunk
from gaia_export.release import DR3, Release
from gaia_export.validate import check_file_size, check_unique_source_ids

SAMPLE_SIZE = 100_000
SAMPLE_SEED = 20261218

FIELDS = (
    "source_id",
    "x_mpc",
    "y_mpc",
    "z_mpc",
    "redshift",
    "light_travel_distance_gly",
    "phot_g_mean_mag",
)
UNITS = {
    "x_mpc": "Mpc",
    "y_mpc": "Mpc",
    "z_mpc": "Mpc",
    "light_travel_distance_gly": "Gly",
    "phot_g_mean_mag": "mag",
}


def sample_rows(
    columns: dict[str, np.ndarray], size: int = SAMPLE_SIZE, seed: int = SAMPLE_SEED
) -> dict[str, np.ndarray]:
    """The same ``size`` rows on every run, kept in their original order."""
    count = len(columns["source_id"])
    if count <= size:
        return dict(columns)
    picked = np.sort(np.random.default_rng(seed).choice(count, size, replace=False))
    return {name: values[picked] for name, values in columns.items()}


def write_galaxy_space3d(
    path: Path, columns: dict[str, np.ndarray], total: int, release: Release = DR3
) -> int:
    """Write the sampled columns. Returns the number of galaxies written."""
    count = write_columnar_json(
        path,
        dataset="galaxy_space3d",
        columns={name: columns[name].tolist() for name in FIELDS},
        fields=field_specs(list(FIELDS), units=UNITS),
        extra={
            "release": release.label,
            "source": (
                f"{release.table('galaxy_candidates')} with redshift_ugc >= 0, "
                f"joined to {release.table('gaia_source')}; random sample of "
                f"{SAMPLE_SIZE:,} (seed {SAMPLE_SEED}). Comoving distance in "
                "Planck 2018, Sun-centred galactic axes."
            ),
            "total": total,
            "license": {"id": LICENSE_ID, "url": LICENSE_URL},
            "credit": CREDIT,
        },
    )
    check_unique_source_ids(path)
    check_file_size(path)
    return count


def export_galaxy_space3d(path: Path, cache_dir: Path, release: Release = DR3) -> int:
    """Sample the cached chunks, downloading any that are missing."""
    release.require("galaxy_space3d")
    raw = concatenate(read_chunk(chunk) for chunk in fetch_chunks(cache_dir, release))
    columns, _ = build_rows(raw)
    total = len(columns["source_id"])
    count = write_galaxy_space3d(path, sample_rows(columns), total, release)
    print(f"{release.label} galaxy 3D map: {count:,} of {total:,} galaxies")
    return count


def galaxy_space3d_totals(path: Path) -> tuple[int, int]:
    """Galaxies drawn and galaxies sampled from, or zeros if the file is missing."""
    if not path.is_file():
        return 0, 0
    payload: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return int(payload["count"]), int(payload["total"])
