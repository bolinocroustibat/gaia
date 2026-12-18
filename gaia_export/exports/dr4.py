"""Gaia DR4 charts, under ``data/processed/dr4/``.

``fetch_gaia`` downloads the catalogue charts, ``fetch_companions`` the planet
candidates. Without either, the manifest entries are rebuilt from the files on
disk.
"""

import json
from pathlib import Path
from typing import Any

from gaia_export.asteroids import (
    asteroid_count,
    fetch_state_vectors,
    fetch_typed_states,
    write_asteroid_orbits,
    write_asteroid_types,
)
from gaia_export.binaries import binary_totals, export_binary_periods, link_binary_total
from gaia_export.binned import (
    fetch_hr_absolute_histogram,
    hr_absolute_source,
    write_hr_diagram_bins,
)
from gaia_export.black_holes import (
    BLACK_HOLES_PATH,
    DR3_BLACK_HOLES_PATH,
    DR3_SOURCE,
    axis_bounds,
    dr3_black_holes,
    fetch_black_holes,
    write_black_holes,
)
from gaia_export.companions import (
    export_planet_candidates,
    export_prerelease_along_scan,
)
from gaia_export.companions.site import (
    PLANET_DISTANCES_PATH,
    PLANET_PERIODS_PATH,
    TRANSIT_SIZES_PATH,
    dr4_exoplanet_entries,
    site_planets,
    write_planet_distances,
    write_planet_periods,
    write_transit_sizes,
)
from gaia_export.exports import datasets
from gaia_export.exports.common import (
    Entries,
    Step,
    catalogue_path,
    check_sizes,
    columnar_count,
    run_steps,
)
from gaia_export.exports.dr3 import funnel_total
from gaia_export.galaxy_distances import export_galaxy_distances, galaxy_distance_count
from gaia_export.galaxy_space3d import export_galaxy_space3d, galaxy_space3d_totals
from gaia_export.manifest import merge_release_entries
from gaia_export.release import DR3, DR4
from gaia_export.stars import export_milky_way_disk, fetch_milky_way_disk_table
from gaia_export.summary import export_summary_live

CATALOG_TOTALS = catalogue_path(DR4, "summary", "catalog_totals.json")
GALAXY_FUNNEL = catalogue_path(DR4, "summary", "galaxy_funnel.json")
HR_DIAGRAM = catalogue_path(DR4, "binned", "hr_diagram_bins.json")
GALAXY_DISTANCES = catalogue_path(DR4, "binned", "galaxy_distances.json")
BINARY_PERIODS = catalogue_path(DR4, "binned", "binary_periods.json")
MILKY_WAY = catalogue_path(DR4, "points", "milky_way_space3d.json")
GALAXY_MAP = catalogue_path(DR4, "points", "galaxy_space3d.json")
ASTEROID_ORBITS = catalogue_path(DR4, "points", "asteroid_orbits.json")
ASTEROID_TYPES = catalogue_path(DR4, "binned", "asteroid_types.json")
COMPANIONS = catalogue_path(DR4, "companions")
EXOPLANET_IDS = ["planet_distances", "planet_periods", "transit_sizes"]


def _columns(path: Path) -> list[dict[str, Any]]:
    columns = json.loads(path.read_text(encoding="utf-8"))["columns"]
    return [
        dict(zip(columns, values, strict=True)) for values in zip(*columns.values())
    ]


def _black_hole_entry(records: list[dict[str, Any]]) -> dict[str, Any]:
    confirmed = sum(r["status"] == "confirmed" for r in records)
    weighed = sum(
        r["status"] == "candidate" and r["mass_msun"] is not None for r in records
    )
    return datasets.black_holes(
        DR4, BLACK_HOLES_PATH, confirmed, len(records) - confirmed, weighed
    )


def _histogram_total(path: Path) -> int:
    if not path.is_file():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8")).get("solutions", 0))


def export_dr4(processed_dir: Path, *, fetch_gaia: bool, fetch_companions: bool) -> int:
    folder = processed_dir / DR4.id

    def summary() -> Entries:
        if fetch_gaia:
            export_summary_live(folder / "summary", DR4)
        if not (processed_dir / CATALOG_TOTALS).is_file():
            return []
        total = funnel_total(processed_dir / GALAXY_FUNNEL)
        return [
            datasets.catalog_totals(DR4, CATALOG_TOTALS),
            datasets.galaxy_funnel(DR4, GALAXY_FUNNEL, total),
        ]

    def black_holes() -> Entries:
        path = processed_dir / BLACK_HOLES_PATH
        if fetch_gaia:
            records = fetch_black_holes(DR4)
            axis = axis_bounds(records)
            write_black_holes(path, records, axis=axis)
            write_black_holes(
                processed_dir / DR3_BLACK_HOLES_PATH,
                dr3_black_holes(),
                axis=axis,
                release=DR3,
                label_all=True,
                source=DR3_SOURCE,
            )
            merge_release_entries(
                processed_dir / "manifest.json",
                DR3.id,
                [datasets.black_holes_found_in_dr3(DR3, DR3_BLACK_HOLES_PATH)],
                owned=["black_holes"],
            )
        return [_black_hole_entry(_columns(path))] if path.is_file() else []

    def galaxy_distances() -> Entries:
        path = processed_dir / GALAXY_DISTANCES
        if fetch_gaia:
            export_galaxy_distances(path, DR4)
        count = galaxy_distance_count(path)
        return (
            [datasets.galaxy_distances(DR4, GALAXY_DISTANCES, count)] if count else []
        )

    def galaxy_map() -> Entries:
        path = processed_dir / GALAXY_MAP
        if fetch_gaia:
            cache = processed_dir.parent / "cache" / "galaxies_3d" / DR4.id
            export_galaxy_space3d(path, cache, DR4)
        count, total = galaxy_space3d_totals(path)
        if not count:
            return []
        return [datasets.galaxy_space3d(DR4, GALAXY_MAP, count, total)]

    def binary_periods() -> Entries:
        path = processed_dir / BINARY_PERIODS
        if fetch_gaia:
            export_binary_periods(path, DR4)
        link_binary_total(folder)
        solutions, binaries = binary_totals(path)
        if not solutions:
            return []
        return [datasets.binary_periods(DR4, BINARY_PERIODS, solutions, binaries)]

    def milky_way() -> Entries:
        if fetch_gaia:
            export_milky_way_disk(
                folder / "points", fetch_milky_way_disk_table(DR4), DR4
            )
        count = columnar_count(processed_dir / MILKY_WAY)
        return [datasets.milky_way(DR4, MILKY_WAY, count)] if count else []

    def hr_diagram() -> Entries:
        path = processed_dir / HR_DIAGRAM
        if fetch_gaia:
            partial = path.with_suffix(".partial.json")
            counts = fetch_hr_absolute_histogram(partial, DR4)
            write_hr_diagram_bins(
                path, counts=counts, source=hr_absolute_source(DR4), release=DR4
            )
            partial.unlink(missing_ok=True)
        return [datasets.hr_diagram(DR4, HR_DIAGRAM)] if path.is_file() else []

    def exoplanets() -> Entries:
        if fetch_companions:
            companions = processed_dir / COMPANIONS
            export_prerelease_along_scan(
                companions / "prerelease_along_scan.json",
                cache_dir=processed_dir.parent / "cache",
            )
            records = export_planet_candidates(
                companions / "planet_candidates.json", release=DR4
            )
            planets = site_planets(records)
            write_planet_distances(processed_dir / PLANET_DISTANCES_PATH, planets)
            write_planet_periods(processed_dir / PLANET_PERIODS_PATH, planets)
            write_transit_sizes(processed_dir / TRANSIT_SIZES_PATH, planets)
        return dr4_exoplanet_entries(
            distances=columnar_count(processed_dir / PLANET_DISTANCES_PATH),
            periods=_histogram_total(processed_dir / PLANET_PERIODS_PATH),
            sizes=columnar_count(processed_dir / TRANSIT_SIZES_PATH),
        )

    def asteroids() -> Entries:
        orbits = processed_dir / ASTEROID_ORBITS
        if fetch_gaia:
            epochs, states = fetch_state_vectors(DR4)
            write_asteroid_orbits(orbits, epochs, states, release=DR4)
            classes, typed = fetch_typed_states(DR4)
            write_asteroid_types(
                processed_dir / ASTEROID_TYPES, classes, typed, release=DR4
            )
        entries = []
        count = asteroid_count(orbits)
        if count:
            entries.append(datasets.asteroid_orbits(DR4, ASTEROID_ORBITS, count))
        typed = asteroid_count(processed_dir / ASTEROID_TYPES)
        if typed:
            entries.append(datasets.asteroid_types(DR4, ASTEROID_TYPES, typed))
        return entries

    steps: list[Step] = [
        ("DR4 summary", ["catalog_totals", "galaxy_funnel"], summary),
        ("DR4 black holes", ["black_holes"], black_holes),
        ("DR4 galaxy distances", ["galaxy_distances"], galaxy_distances),
        ("DR4 galaxy 3D map", ["galaxy_space3d"], galaxy_map),
        ("DR4 binary periods", ["binary_periods"], binary_periods),
        ("DR4 Milky Way sample", ["milky_way_space3d"], milky_way),
        ("DR4 asteroids", ["asteroid_orbits", "asteroid_types"], asteroids),
        ("DR4 exoplanets", EXOPLANET_IDS, exoplanets),
        # Last: about twenty archive jobs over the whole catalogue.
        ("DR4 HR diagram", ["hr_diagram_bins"], hr_diagram),
    ]
    code = run_steps(
        processed_dir, DR4.id, steps, refreshed=fetch_gaia or fetch_companions
    )
    check_sizes(folder)
    return code
