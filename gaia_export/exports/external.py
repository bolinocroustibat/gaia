"""Data from outside Gaia, under ``data/processed/external/``: NASA and Euclid."""

import sys
from pathlib import Path

from gaia_export.euclid import (
    EuclidArchiveError,
    export_euclid_crossmatch,
    manifest_entries,
)
from gaia_export.exoplanets import export_giant_orbits, giant_orbits_count
from gaia_export.exports import datasets
from gaia_export.exports.common import Entries, Step, external_path, run_steps

GIANT_ORBITS = external_path("nasa", "giant_orbits.json")
EUCLID_CROSSMATCH = external_path("euclid", "crossmatch.json")


def export_external(
    processed_dir: Path, *, fetch_exoplanets: bool, fetch_euclid: bool
) -> int:
    def giant_orbits() -> Entries:
        path = processed_dir / GIANT_ORBITS
        if fetch_exoplanets:
            export_giant_orbits(path)
        count = giant_orbits_count(path)
        return [datasets.giant_orbits(GIANT_ORBITS, count)] if count else []

    def euclid() -> Entries:
        path = processed_dir / EUCLID_CROSSMATCH
        if fetch_euclid:
            try:
                export_euclid_crossmatch(
                    path, cache_dir=processed_dir.parent / "cache" / "euclid"
                )
            except EuclidArchiveError as exc:
                print(
                    f"Euclid comparison not refreshed, the file on disk is kept: {exc}",
                    file=sys.stderr,
                )
        return manifest_entries(path, EUCLID_CROSSMATCH)

    steps: list[Step] = [
        ("NASA giant orbits", ["giant_orbits"], giant_orbits),
        ("Euclid comparison", ["euclid_overlap", "euclid_recovery"], euclid),
    ]
    return run_steps(
        processed_dir, None, steps, refreshed=fetch_exoplanets or fetch_euclid
    )
