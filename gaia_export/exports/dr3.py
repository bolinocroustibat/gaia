"""Gaia DR3 charts, under ``data/processed/dr3/``.

Without ``fetch_gaia`` nothing is downloaded: the manifest entries are rebuilt
from the files on disk.
"""

import json
from pathlib import Path

from gaia_export.asteroids import (
    asteroid_count,
    asteroid_shown,
    fetch_state_vectors,
    write_asteroid_orbits,
)
from gaia_export.binaries import binary_totals, export_binary_periods, link_binary_total
from gaia_export.binned import (
    fetch_hr_absolute_histogram,
    hr_absolute_source,
    write_hr_diagram_bins,
)
from gaia_export.black_holes import DR3_BLACK_HOLES_PATH
from gaia_export.exports import datasets
from gaia_export.exports.common import (
    Entries,
    Step,
    catalogue_path,
    check_sizes,
    columnar_count,
    run_steps,
)
from gaia_export.galaxies import export_local_galaxies
from gaia_export.galaxy_distances import export_galaxy_distances, galaxy_distance_count
from gaia_export.release import DR3
from gaia_export.stars import (
    export_disk_stars_sample,
    export_milky_way_disk,
    fetch_disk_stars_table,
    fetch_milky_way_disk_table,
)
from gaia_export.summary import export_summary

SUMMARY = catalogue_path(DR3, "summary")
CATALOG_TOTALS = catalogue_path(DR3, "summary", "catalog_totals.json")
GALAXY_FUNNEL = catalogue_path(DR3, "summary", "galaxy_funnel.json")
HR_DIAGRAM = catalogue_path(DR3, "binned", "hr_diagram_bins.json")
GALAXY_DISTANCES = catalogue_path(DR3, "binned", "galaxy_distances.json")
BINARY_PERIODS = catalogue_path(DR3, "binned", "binary_periods.json")
MILKY_WAY = catalogue_path(DR3, "points", "milky_way_space3d.json")
ASTEROID_POSITIONS = catalogue_path(DR3, "points", "asteroid_orbits.json")


def funnel_total(path: Path) -> int:
    steps = json.loads(path.read_text(encoding="utf-8"))["steps"]
    return next(int(s["count"]) for s in steps if s["id"] == "galaxy_candidates_total")


def export_dr3(processed_dir: Path, *, fetch_gaia: bool, galaxies_csv: Path) -> int:
    folder = processed_dir / DR3.id

    def summary() -> Entries:
        if fetch_gaia or not (processed_dir / CATALOG_TOTALS).is_file():
            export_summary(folder, fetch_gaia=fetch_gaia)
        total = funnel_total(processed_dir / GALAXY_FUNNEL)
        return [
            datasets.catalog_totals(DR3, CATALOG_TOTALS),
            datasets.galaxy_funnel(DR3, GALAXY_FUNNEL, total),
        ]

    def hr_diagram() -> Entries:
        path = processed_dir / HR_DIAGRAM
        if fetch_gaia:
            partial = path.with_suffix(".partial.json")
            counts = fetch_hr_absolute_histogram(partial, DR3)
            write_hr_diagram_bins(
                path, counts=counts, source=hr_absolute_source(DR3), release=DR3
            )
            partial.unlink(missing_ok=True)
        return [datasets.hr_diagram(DR3, HR_DIAGRAM)] if path.is_file() else []

    def galaxy_distances() -> Entries:
        path = processed_dir / GALAXY_DISTANCES
        if fetch_gaia:
            export_galaxy_distances(path, DR3)
        count = galaxy_distance_count(path)
        return (
            [datasets.galaxy_distances(DR3, GALAXY_DISTANCES, count)] if count else []
        )

    def binary_periods() -> Entries:
        path = processed_dir / BINARY_PERIODS
        if fetch_gaia:
            export_binary_periods(path, DR3)
        link_binary_total(folder)
        solutions, binaries = binary_totals(path)
        if not solutions:
            return []
        return [datasets.binary_periods(DR3, BINARY_PERIODS, solutions, binaries)]

    def milky_way() -> Entries:
        if fetch_gaia:
            export_milky_way_disk(folder / "points", fetch_milky_way_disk_table(DR3))
            export_disk_stars_sample(folder / "points", fetch_disk_stars_table(DR3))
        count = columnar_count(processed_dir / MILKY_WAY)
        return [datasets.milky_way(DR3, MILKY_WAY, count)] if count else []

    def black_holes() -> Entries:
        if not (processed_dir / DR3_BLACK_HOLES_PATH).is_file():
            return []
        return [datasets.black_holes_found_in_dr3(DR3, DR3_BLACK_HOLES_PATH)]

    if galaxies_csv.is_file():
        export_local_galaxies(galaxies_csv, folder / "points")

    def asteroids() -> Entries:
        positions = processed_dir / ASTEROID_POSITIONS
        if fetch_gaia:
            epochs, states = fetch_state_vectors(DR3)
            write_asteroid_orbits(positions, epochs, states, release=DR3)
        entries = []
        count = asteroid_count(positions)
        if count:
            entries.append(
                datasets.asteroid_positions(
                    DR3,
                    ASTEROID_POSITIONS,
                    count,
                    asteroid_shown(positions),
                )
            )
        return entries

    steps: list[Step] = [
        ("DR3 summary", ["catalog_totals", "galaxy_funnel"], summary),
        ("DR3 HR diagram", ["hr_diagram_bins"], hr_diagram),
        ("DR3 galaxy distances", ["galaxy_distances"], galaxy_distances),
        ("DR3 binary periods", ["binary_periods"], binary_periods),
        ("DR3 Milky Way sample", ["milky_way_space3d"], milky_way),
        ("DR3 asteroids", ["asteroid_positions"], asteroids),
        ("DR3 black holes", ["black_holes"], black_holes),
    ]
    code = run_steps(processed_dir, DR3.id, steps, refreshed=fetch_gaia)
    check_sizes(folder)
    return code
