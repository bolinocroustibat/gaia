"""Gaia DR1 charts, under ``data/processed/dr1/``: catalogue totals and the Milky
Way sample of TGAS stars, the only charts DR1 has data for.
"""

from pathlib import Path

from gaia_export.exports import datasets
from gaia_export.exports.common import (
    Entries,
    Step,
    catalogue_path,
    check_sizes,
    columnar_count,
    run_steps,
)
from gaia_export.release import DR1
from gaia_export.stars import export_milky_way_disk, fetch_milky_way_disk_table
from gaia_export.summary import export_summary_reference

CATALOG_TOTALS = catalogue_path(DR1, "summary", "catalog_totals.json")
MILKY_WAY = catalogue_path(DR1, "points", "milky_way_space3d.json")


def export_dr1(processed_dir: Path, *, fetch_gaia: bool) -> int:
    folder = processed_dir / DR1.id

    def summary() -> Entries:
        if fetch_gaia:
            export_summary_reference(folder / "summary", DR1)
        if not (processed_dir / CATALOG_TOTALS).is_file():
            return []
        return [datasets.catalog_totals(DR1, CATALOG_TOTALS)]

    def milky_way() -> Entries:
        if fetch_gaia:
            export_milky_way_disk(
                folder / "points", fetch_milky_way_disk_table(DR1), DR1
            )
        count = columnar_count(processed_dir / MILKY_WAY)
        return [datasets.milky_way(DR1, MILKY_WAY, count)] if count else []

    steps: list[Step] = [
        ("DR1 summary", ["catalog_totals"], summary),
        ("DR1 Milky Way sample", ["milky_way_space3d"], milky_way),
    ]
    code = run_steps(processed_dir, DR1.id, steps, refreshed=fetch_gaia)
    check_sizes(folder)
    return code
