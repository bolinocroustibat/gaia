"""Orbital-period histogram for Gaia non-single stars.

Periods come from ``nss_two_body_orbit``. Alternative and targeted-search
solutions are left out so one star is not counted twice. A star can still hold
two kept solutions, mostly an astrometric orbit and a separate spectroscopic
one: it is counted once, in "both" when the two come from different methods.
Acceleration and trend solutions live in other tables and have no period.

DR4 renames the type column from ``nss_solution_type`` to ``solution_type``
and adds solution types; both releases' names are listed below. DR4 also fits
pulsating stars and variability-induced movers with the same orbit model: those
are not orbits of two stars, so they are left out too.
"""

import json
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from gaia_export.archive import run_query
from gaia_export.constants import CREDIT, LICENSE_ID, LICENSE_URL
from gaia_export.release import DR3, Release
from gaia_export.validate import check_file_size

# 0.1 dex in log10(period in days). Bin i covers [10^(i/10), 10^((i+1)/10)).
BIN_PER_DEX = 10

LABEL = "Comment Gaia les voit-elle tourner ?"


def binary_periods_help(solutions: int, binaries: int) -> str:
    return (
        "Une étoile binaire, ce sont deux étoiles liées par la gravité, qui tournent "
        "l’une autour de l’autre. Gaia les voit tourner de trois façons, selon la "
        "durée d’un tour : les tours courts quand une étoile passe devant l’autre et "
        "que la lumière baisse ; les tours moyens quand l’étoile s’approche puis "
        "s’éloigne de nous ; les tours longs quand elle se déplace de côté dans le "
        "ciel.\n\n"
        f"Parmi les {_french_count(binaries)} étoiles binaires probables "
        f"qu’elle a repérées, Gaia a pu mesurer {_french_count(solutions)} orbites : "
        "ce sont celles du graphique. Les autres, elle ne les a pas encore observées "
        "assez longtemps pour voir un tour complet."
    )


def _french_count(value: int) -> str:
    return f"{value:,}".replace(",", "\u202f")


def binary_totals(path: Path) -> tuple[int, int]:
    if not path.is_file():
        return 0, 0
    payload = json.loads(path.read_text(encoding="utf-8"))
    return int(payload.get("solutions", 0)), int(payload.get("binaries", 0))


# Stack order in the chart: short eclipses at the bottom, slow sky wobble above,
# and orbits seen through two methods on top.
SERIES_TYPES: dict[str, tuple[str, ...]] = {
    "eclipse": ("EclipsingBinary",),
    # SB1C and SB2C are the circular spectroscopic orbits. With SB1 and SB2
    # they are the 186,905 spectroscopic solutions of Gaia DR3. The DR4
    # ScanAngle variants fit a velocity amplitude that depends on the scan angle.
    "spectrum": (
        "SB1",
        "SB1C",
        "SB2",
        "SB2C",
        "SB1ScanAngleK1",
        "SB1ScanAngleK12",
        "SB2ScanAngleK1",
        "SB2ScanAngleK12",
    ),
    "position": ("Orbital",),
    "both": (
        "AstroSpectroSB1",
        "AstroSpectroSB2",
        "EclipsingSpectro",
        "EclipsingSpectroSB1",
        "EclipsingSpectroSB2",
    ),
}
SERIES_ORDER = tuple(SERIES_TYPES)
# Which solution's period a star with several solutions is drawn at.
SERIES_PRIORITY = ("both", "position", "spectrum", "eclipse")
TYPE_TO_SERIES = {
    name: series_id for series_id, names in SERIES_TYPES.items() for name in names
}
EXCLUDED_TYPES = frozenset(
    {
        "OrbitalAlternative",
        "OrbitalAlternativeValidated",
        "OrbitalTargetedSearch",
        "OrbitalTargetedSearchValidated",
        # DR4: an orbit whose period is not pinned down.
        "OrbitalPoorlyConstrained",
    }
)
# DR4 types fitted with the orbit model that are not two stars in orbit.
NOT_ORBIT_TYPES = frozenset(
    {
        "Pulsation",
        "PulsationScanAngleK1",
        "PulsationScanAngleK12",
        "VIMO",
    }
)


def _type_column(release: Release) -> str:
    return "nss_solution_type" if release.id == DR3.id else "solution_type"


def binary_period_source(release: Release = DR3) -> str:
    """Describe the period histogram for one release."""
    release.require("binary_periods")
    kept = ", ".join(TYPE_TO_SERIES)
    skipped = ", ".join(sorted(EXCLUDED_TYPES))
    not_orbits = ", ".join(sorted(NOT_ORBIT_TYPES))
    return (
        f"{release.table('nss_two_body_orbit')} with period > 0, "
        f"counted in steps of 0.1 dex. Kept solution types: {kept}. "
        f"Skipped so the same star is not counted twice, or as poorly constrained: "
        f"{skipped}. Skipped as not two stars in orbit: {not_orbits}. "
        "A star with several kept solutions counts once, in both when they come "
        "from different methods."
    )


def _meta(*, source: str, release: Release = DR3) -> dict[str, Any]:
    return {
        "release": release.label,
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source,
        "license": {"id": LICENSE_ID, "url": LICENSE_URL},
        "credit": CREDIT,
    }


def _sql_in(names: frozenset[str] | tuple[str, ...]) -> str:
    return ", ".join(f"'{name}'" for name in names)


def binary_period_query(release: Release = DR3) -> str:
    """Count orbits in period bins, one row per solution type and bin."""
    release.require("binary_periods")
    column = _type_column(release)
    return f"""
SELECT solution_type, period_bin, COUNT(*) AS n
FROM (
  SELECT {column} AS solution_type, FLOOR(LOG10(period) * {BIN_PER_DEX}) AS period_bin
  FROM {release.table("nss_two_body_orbit")}
  WHERE period > 0
) AS binned
GROUP BY solution_type, period_bin
""".strip()


def binary_source_count_query(release: Release = DR3) -> str:
    """Count distinct stars among the solution types kept in the histogram."""
    release.require("binary_periods")
    kept = _sql_in(tuple(TYPE_TO_SERIES))
    return f"""
SELECT COUNT(DISTINCT source_id) AS n_sources
FROM {release.table("nss_two_body_orbit")}
WHERE period > 0
  AND {_type_column(release)} IN ({kept})
""".strip()


def repeated_star_query(release: Release = DR3) -> str:
    """List the kept solutions of stars that hold more than one, binned as in
    ``binary_period_query``."""
    release.require("binary_periods")
    column = _type_column(release)
    kept = _sql_in(tuple(TYPE_TO_SERIES))
    table = release.table("nss_two_body_orbit")
    return f"""
SELECT o.source_id, o.{column} AS solution_type,
  FLOOR(LOG10(o.period) * {BIN_PER_DEX}) AS period_bin
FROM {table} AS o
JOIN (
  SELECT source_id
  FROM {table}
  WHERE period > 0 AND {column} IN ({kept})
  GROUP BY source_id
  HAVING COUNT(*) > 1
) AS repeated ON o.source_id = repeated.source_id
WHERE o.period > 0
  AND o.{column} IN ({kept})
""".strip()


def _as_int(value: Any) -> int:
    if hasattr(value, "item"):
        value = value.item()
    return int(value)


def _text(value: Any) -> str:
    if value is None or value is np.ma.masked or np.ma.is_masked(value):
        return ""
    return str(value).strip()


def _edge(index: int) -> float:
    return 10 ** (index / BIN_PER_DEX)


def histogram_from_rows(
    rows: list[tuple[str, int, int]],
    repeats: Sequence[tuple[int, str, int]] = (),
) -> dict[str, Any]:
    """Turn ``(solution type, bin index, count)`` rows into series of counts.

    ``repeats`` lists ``(source id, solution type, bin index)`` for stars with
    several kept solutions: each such star is counted once, in "both" when its
    solutions come from different series, at the period of its first series in
    ``SERIES_PRIORITY``.

    Raises when a solution type is neither kept nor an excluded duplicate.
    """
    skipped = 0
    not_orbits = 0
    by_series: dict[str, dict[int, int]] = {series_id: {} for series_id in SERIES_ORDER}
    for solution_type, bin_index, count in rows:
        name = solution_type.strip()
        series_id = TYPE_TO_SERIES.get(name)
        if series_id is None:
            if name in EXCLUDED_TYPES:
                skipped += count
                continue
            if name in NOT_ORBIT_TYPES:
                not_orbits += count
                continue
            msg = f"unknown solution type {name!r}"
            raise ValueError(msg)
        bins = by_series[series_id]
        bins[bin_index] = bins.get(bin_index, 0) + count

    merged = _count_repeated_stars_once(by_series, repeats)

    occupied = [
        index for bins in by_series.values() for index, n in bins.items() if n > 0
    ]
    if not occupied:
        msg = "Gaia returned no binary orbits with a published period"
        raise ValueError(msg)

    first = min(occupied)
    last = max(occupied)
    indexes = range(first, last + 1)
    edges = [_edge(index) for index in range(first, last + 2)]
    counts_by_series = {
        series_id: [int(by_series[series_id].get(index, 0)) for index in indexes]
        for series_id in SERIES_ORDER
    }
    series = [
        {"id": series_id, "counts": counts}
        for series_id, counts in counts_by_series.items()
    ]
    solutions = sum(sum(counts) for counts in counts_by_series.values())
    return {
        "period": {"id": "period_day", "unit": "day", "edges": edges},
        "series": series,
        "solutions": solutions,
        "skipped_alternative": skipped,
        "skipped_not_orbit": not_orbits,
        "merged_repeats": merged,
    }


def _count_repeated_stars_once(
    by_series: dict[str, dict[int, int]], repeats: Sequence[tuple[int, str, int]]
) -> int:
    """Replace each repeated star's solutions by one count. Returns how many
    solutions were removed."""
    by_star: dict[int, list[tuple[str, int]]] = {}
    for source_id, solution_type, bin_index in repeats:
        series_id = TYPE_TO_SERIES[solution_type.strip()]
        by_star.setdefault(source_id, []).append((series_id, bin_index))
    removed = 0
    for solutions in by_star.values():
        for series_id, bin_index in solutions:
            bins = by_series[series_id]
            if bins.get(bin_index, 0) <= 0:
                msg = "repeated solutions do not match the period histogram"
                raise ValueError(msg)
            bins[bin_index] -= 1
        series_ids = {series_id for series_id, _ in solutions}
        first = min(solutions, key=lambda item: SERIES_PRIORITY.index(item[0]))
        target = "both" if len(series_ids) > 1 else first[0]
        by_series[target][first[1]] = by_series[target].get(first[1], 0) + 1
        removed += len(solutions) - 1
    return removed


def fetch_binary_period_rows(
    release: Release = DR3,
) -> list[tuple[str, int, int]]:
    """Download one ``(solution type, bin, count)`` row per archive group."""
    table = run_query(
        binary_period_query(release),
        main_table=release.table("nss_two_body_orbit"),
    )
    rows: list[tuple[str, int, int]] = []
    for row in table:
        rows.append(
            (
                _text(row["solution_type"]),
                _as_int(row["period_bin"]),
                _as_int(row["n"]),
            )
        )
    return rows


def fetch_repeated_stars(release: Release = DR3) -> list[tuple[int, str, int]]:
    """Download ``(source id, solution type, bin)`` for stars with several
    kept solutions."""
    table = run_query(
        repeated_star_query(release),
        main_table=release.table("nss_two_body_orbit"),
    )
    return [
        (
            _as_int(row["source_id"]),
            _text(row["solution_type"]),
            _as_int(row["period_bin"]),
        )
        for row in table
    ]


def fetch_binary_source_count(release: Release = DR3) -> int:
    """Return how many distinct stars have a kept orbital period."""
    table = run_query(
        binary_source_count_query(release),
        main_table=release.table("nss_two_body_orbit"),
    )
    return _as_int(table["n_sources"][0])


def write_binary_periods(
    path: Path,
    histogram: dict[str, Any],
    *,
    sources: int,
    source: str,
    release: Release = DR3,
) -> int:
    """Write the histogram JSON. Returns the number of orbits in the bins."""
    payload = {
        **_meta(source=source, release=release),
        "period": histogram["period"],
        "series": histogram["series"],
        "solutions": histogram["solutions"],
        "sources": sources,
        "skipped_alternative": histogram["skipped_alternative"],
        "skipped_not_orbit": histogram["skipped_not_orbit"],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    check_file_size(path)
    return int(histogram["solutions"])


def binary_period_count(path: Path) -> int:
    if not path.is_file():
        return 0
    payload = json.loads(path.read_text(encoding="utf-8"))
    return int(payload.get("solutions", 0))


def export_binary_periods(path: Path, release: Release = DR3) -> int:
    """Query the archive and write the period histogram."""
    rows = fetch_binary_period_rows(release)
    histogram = histogram_from_rows(rows, fetch_repeated_stars(release))
    sources = fetch_binary_source_count(release)
    if histogram["solutions"] != sources:
        msg = (
            f"{histogram['solutions']:,} stars in the histogram, "
            f"{sources:,} distinct stars in the archive"
        )
        raise ValueError(msg)
    total = write_binary_periods(
        path,
        histogram,
        sources=sources,
        source=binary_period_source(release),
        release=release,
    )
    skipped = histogram["skipped_alternative"]
    print(
        f"Binary periods: {total:,} orbits, {sources:,} stars, "
        f"skipped alternative solutions: {skipped:,}"
    )
    return total


def link_binary_total(release_dir: Path) -> int | None:
    """Copy the likely-binary count of the catalogue totals into the period file.

    The chart caption says how many orbits are measured "out of" all likely
    binaries, so both numbers must come from the same release. Returns the count
    written, or None when either file is missing.
    """
    totals_path = release_dir / "summary" / "catalog_totals.json"
    periods_path = release_dir / "binned" / "binary_periods.json"
    if not totals_path.is_file() or not periods_path.is_file():
        return None
    totals = json.loads(totals_path.read_text(encoding="utf-8"))
    binaries = next(
        (int(row["count"]) for row in totals["rows"] if row["id"] == "binary_stars"),
        None,
    )
    if binaries is None:
        return None
    payload = json.loads(periods_path.read_text(encoding="utf-8"))
    payload["binaries"] = binaries
    periods_path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    return binaries
