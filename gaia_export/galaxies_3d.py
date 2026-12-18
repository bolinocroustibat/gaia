"""Galaxy candidates with a redshift, placed in 3D around the Sun.

One CSV row per galaxy of ``galaxy_candidates`` with ``redshift_ugc`` set, for
publication on data.gouv.fr. The archive is queried in twelve chunks of
``source_id``, one per HEALPix level-0 pixel, each cached on disk so a failed
run resumes.
"""

import csv
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from gaia_export.archive import run_query
from gaia_export.release import DR3, Release

# source_id // 2**59 is the HEALPix level-0 pixel, 0 to 11.
CHUNK_SHIFT = 2**59
CHUNKS = 12
SPEED_OF_LIGHT_KM_S = 299792.458
MPC_TO_GLY = 3.261563777e-3
Z_GRID_STEP = 1e-4

COLUMNS = (
    "source_id",
    "ra",
    "dec",
    "l",
    "b",
    "phot_g_mean_mag",
    "redshift",
    "redshift_lower",
    "redshift_upper",
    "comoving_distance_mpc",
    "comoving_distance_lower_mpc",
    "comoving_distance_upper_mpc",
    "light_travel_distance_gly",
    "x_mpc",
    "y_mpc",
    "z_mpc",
)


def galaxies_3d_query(chunk: int, release: Release = DR3) -> str:
    """Galaxies with a redshift whose ``source_id`` falls in one level-0 pixel.

    The first and last chunks are open-ended, so every ``source_id`` lands in
    exactly one chunk.
    """
    release.require("galaxies_3d")
    if not 0 <= chunk < CHUNKS:
        msg = f"chunk must be between 0 and {CHUNKS - 1}, not {chunk}"
        raise ValueError(msg)
    bounds = []
    if chunk > 0:
        bounds.append(f"c.source_id >= {chunk * CHUNK_SHIFT}")
    if chunk < CHUNKS - 1:
        bounds.append(f"c.source_id < {(chunk + 1) * CHUNK_SHIFT}")
    where = " AND ".join(["c.redshift_ugc IS NOT NULL", *bounds])
    return f"""
SELECT c.source_id, g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag,
       c.redshift_ugc, c.redshift_ugc_lower, c.redshift_ugc_upper
FROM {release.table("galaxy_candidates")} AS c
JOIN {release.table("gaia_source")} AS g USING (source_id)
WHERE {where}
""".strip()


@dataclass(frozen=True, slots=True)
class DistanceTable:
    """Comoving and light-travel distances on a redshift grid, in Mpc."""

    z: np.ndarray
    comoving: np.ndarray
    light_travel: np.ndarray

    def comoving_mpc(self, redshift: np.ndarray) -> np.ndarray:
        return np.interp(redshift, self.z, self.comoving)

    def light_travel_mpc(self, redshift: np.ndarray) -> np.ndarray:
        return np.interp(redshift, self.z, self.light_travel)


def distance_table(z_max: float) -> DistanceTable:
    """Integrate the Planck 2018 expansion up to ``z_max``.

    Astropy's distance methods need SciPy, which this project does not install;
    ``efunc`` does not, and includes radiation and neutrinos.
    """
    from astropy.cosmology import Planck18

    cosmology: Any = Planck18
    hubble_distance = SPEED_OF_LIGHT_KM_S / float(cosmology.H0.value)
    steps = max(2, math.ceil(max(z_max, Z_GRID_STEP) / Z_GRID_STEP) + 1)
    z = np.linspace(0.0, steps * Z_GRID_STEP, steps + 1)
    inverse_e = 1.0 / np.asarray(cosmology.efunc(z), dtype=float)

    def cumulative(integrand: np.ndarray) -> np.ndarray:
        areas = 0.5 * (integrand[1:] + integrand[:-1]) * np.diff(z)
        return hubble_distance * np.concatenate([[0.0], np.cumsum(areas)])

    return DistanceTable(
        z=z,
        comoving=cumulative(inverse_e),
        light_travel=cumulative(inverse_e / (1.0 + z)),
    )


def heliocentric_xyz(
    l_deg: np.ndarray, b_deg: np.ndarray, distance: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Galactic Cartesian axes: x toward the Galactic centre, z toward the north pole."""
    l_rad = np.radians(l_deg)
    b_rad = np.radians(b_deg)
    return (
        distance * np.cos(b_rad) * np.cos(l_rad),
        distance * np.cos(b_rad) * np.sin(l_rad),
        distance * np.sin(b_rad),
    )


def _float(value: str) -> float:
    return float(value) if value not in {"", "null", "--"} else math.nan


def read_chunk(path: Path) -> dict[str, np.ndarray]:
    """Columns of one archive CSV, with ``source_id`` kept as text."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = [
        "ra",
        "dec",
        "l",
        "b",
        "phot_g_mean_mag",
        "redshift_ugc",
        "redshift_ugc_lower",
        "redshift_ugc_upper",
    ]
    columns = {name: np.array([_float(row[name]) for row in rows]) for name in names}
    columns["source_id"] = np.array([row["source_id"] for row in rows], dtype=object)
    return columns


def concatenate(chunks: Iterable[dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    parts = list(chunks)
    if not parts:
        msg = "no chunk to concatenate"
        raise ValueError(msg)
    return {name: np.concatenate([part[name] for part in parts]) for name in parts[0]}


def build_rows(raw: dict[str, np.ndarray]) -> tuple[dict[str, np.ndarray], int]:
    """Distances and positions for every galaxy with a redshift of zero or more.

    Returns the columns and the number of galaxies dropped for a negative
    redshift, where no distance is defined.
    """
    redshift = raw["redshift_ugc"]
    keep = np.isfinite(redshift) & (redshift >= 0)
    skipped = int(np.count_nonzero(~keep))
    kept = {name: values[keep] for name, values in raw.items()}
    redshift = kept["redshift_ugc"]
    lower = np.clip(kept["redshift_ugc_lower"], 0.0, None)
    upper = kept["redshift_ugc_upper"]

    z_max = float(np.nanmax(np.concatenate([redshift, upper]))) if len(redshift) else 0
    table = distance_table(z_max)
    comoving = table.comoving_mpc(redshift)
    x, y, z = heliocentric_xyz(kept["l"], kept["b"], comoving)
    columns = {
        "source_id": kept["source_id"],
        "ra": kept["ra"],
        "dec": kept["dec"],
        "l": kept["l"],
        "b": kept["b"],
        "phot_g_mean_mag": kept["phot_g_mean_mag"],
        "redshift": redshift,
        "redshift_lower": kept["redshift_ugc_lower"],
        "redshift_upper": upper,
        "comoving_distance_mpc": comoving,
        "comoving_distance_lower_mpc": _where_finite(lower, table.comoving_mpc),
        "comoving_distance_upper_mpc": _where_finite(upper, table.comoving_mpc),
        "light_travel_distance_gly": table.light_travel_mpc(redshift) * MPC_TO_GLY,
        "x_mpc": x,
        "y_mpc": y,
        "z_mpc": z,
    }
    order = np.argsort(columns["comoving_distance_mpc"], kind="stable")
    return {name: values[order] for name, values in columns.items()}, skipped


def _where_finite(redshift: np.ndarray, convert: Any) -> np.ndarray:
    result = np.full(redshift.shape, math.nan)
    finite = np.isfinite(redshift)
    result[finite] = convert(redshift[finite])
    return result


DECIMALS = {
    "ra": 6,
    "dec": 6,
    "l": 6,
    "b": 6,
    "phot_g_mean_mag": 3,
    "redshift": 4,
    "redshift_lower": 4,
    "redshift_upper": 4,
    "comoving_distance_mpc": 1,
    "comoving_distance_lower_mpc": 1,
    "comoving_distance_upper_mpc": 1,
    "light_travel_distance_gly": 3,
    "x_mpc": 1,
    "y_mpc": 1,
    "z_mpc": 1,
}


def _format(value: Any, decimals: int | None) -> str:
    if decimals is None:
        return str(value)
    number = float(value)
    if not math.isfinite(number):
        return ""
    text = f"{number:.{decimals}f}"
    return "0" + text[2:] if text.startswith("-0") and float(text) == 0 else text


def write_csv(path: Path, columns: dict[str, np.ndarray]) -> int:
    """Write the columns in ``COLUMNS`` order. Returns the number of rows."""
    path.parent.mkdir(parents=True, exist_ok=True)
    count = len(columns["source_id"])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        series: Sequence[tuple[np.ndarray, int | None]] = [
            (columns[name], DECIMALS.get(name)) for name in COLUMNS
        ]
        for index in range(count):
            writer.writerow([_format(values[index], dec) for values, dec in series])
    return count


def chunk_path(cache_dir: Path, chunk: int) -> Path:
    return cache_dir / f"chunk_{chunk:02d}.csv"


def fetch_chunks(cache_dir: Path, release: Release = DR3) -> list[Path]:
    """Download every chunk not yet cached. Returns the twelve cached files."""
    paths = []
    for chunk in range(CHUNKS):
        path = chunk_path(cache_dir, chunk)
        if not path.is_file():
            partial = path.with_suffix(".partial.csv")
            table = run_query(
                galaxies_3d_query(chunk, release),
                main_table=release.table("galaxy_candidates"),
            )
            partial.parent.mkdir(parents=True, exist_ok=True)
            table.write(partial, format="ascii.csv", overwrite=True)
            partial.replace(path)
            print(f"{release.label} galaxies 3D: chunk {chunk + 1}/{CHUNKS} cached")
        paths.append(path)
    return paths


def export_galaxies_3d(output: Path, cache_dir: Path, release: Release = DR3) -> int:
    """Fetch, compute and write the CSV. Returns the number of galaxies written."""
    paths = fetch_chunks(cache_dir, release)
    raw = concatenate(read_chunk(path) for path in paths)
    columns, skipped = build_rows(raw)
    total = write_csv(output, columns)
    print(
        f"{release.label} galaxies 3D: {total:,} galaxies written to {output}, "
        f"skipped negative redshift: {skipped:,}"
    )
    return total
