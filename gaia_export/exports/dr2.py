"""Gaia DR2 charts, under ``data/processed/dr2/``: catalogue totals, HR diagram
and Milky Way sample, the only charts DR2 has data for.
"""

from pathlib import Path

from gaia_export.binned import (
    fetch_hr_absolute_histogram,
    hr_absolute_source,
    write_hr_diagram_bins,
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
from gaia_export.release import DR2
from gaia_export.stars import export_milky_way_disk, fetch_milky_way_disk_table
from gaia_export.summary import export_summary_reference

CATALOG_TOTALS = catalogue_path(DR2, "summary", "catalog_totals.json")
HR_DIAGRAM = catalogue_path(DR2, "binned", "hr_diagram_bins.json")
MILKY_WAY = catalogue_path(DR2, "points", "milky_way_space3d.json")


def export_dr2(processed_dir: Path, *, fetch_gaia: bool) -> int:
    folder = processed_dir / DR2.id

    def summary() -> Entries:
        if fetch_gaia:
            export_summary_reference(folder / "summary", DR2)
        if not (processed_dir / CATALOG_TOTALS).is_file():
            return []
        return [datasets.catalog_totals(DR2, CATALOG_TOTALS)]

    def milky_way() -> Entries:
        if fetch_gaia:
            export_milky_way_disk(
                folder / "points", fetch_milky_way_disk_table(DR2), DR2
            )
        count = columnar_count(processed_dir / MILKY_WAY)
        return [datasets.milky_way(DR2, MILKY_WAY, count)] if count else []

    def hr_diagram() -> Entries:
        path = processed_dir / HR_DIAGRAM
        if fetch_gaia:
            partial = path.with_suffix(".partial.json")
            counts = fetch_hr_absolute_histogram(partial, DR2)
            write_hr_diagram_bins(
                path, counts=counts, source=hr_absolute_source(DR2), release=DR2
            )
            partial.unlink(missing_ok=True)
        return [datasets.hr_diagram(DR2, HR_DIAGRAM)] if path.is_file() else []

    steps: list[Step] = [
        ("DR2 summary", ["catalog_totals"], summary),
        ("DR2 Milky Way sample", ["milky_way_space3d"], milky_way),
        ("DR2 HR diagram", ["hr_diagram_bins"], hr_diagram),
    ]
    code = run_steps(processed_dir, DR2.id, steps, refreshed=fetch_gaia)
    check_sizes(folder)
    return code
