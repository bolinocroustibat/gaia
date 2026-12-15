"""Summary JSON exports (tier A)."""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from gaia_export.archive import run_query
from gaia_export.black_holes import fetch_confirmed_count
from gaia_export.constants import (
    CREDIT,
    DR3_BLACK_HOLES,
    EXOPLANET_CANDIDATES,
    LICENSE_ID,
    LICENSE_URL,
    SNAPSHOT_CATALOG_TOTALS,
    SNAPSHOT_DR3_SOLAR_SYSTEM,
    SNAPSHOT_GALAXY_FUNNEL,
    SNAPSHOT_QSO_PURE_SUBSAMPLE_TOTAL,
)
from gaia_export.quasars import count_pure_qso_candidates
from gaia_export.release import DR3, DR4, Release
from gaia_export.solar_system import fetch_solar_system_counts, solar_system_rows


def _meta(*, source: str, release: Release = DR3) -> dict[str, Any]:
    return {
        "release": release.label,
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source,
        "license": {"id": LICENSE_ID, "url": LICENSE_URL},
        "credit": CREDIT,
    }


# non_single_star bits 0 to 2: astrometric, spectroscopic, eclipsing binary.
# DR4 adds bit 3 for resolved astrometric binaries (two sources seen apart, about
# 39 million with no other bit). They are not counted, so DR3 and DR4 count the
# same thing: binaries whose orbital motion Gaia detected.
ORBITAL_BINARY_BITS = 0b0111


def is_likely_binary(code: int | None) -> bool:
    return code is not None and bool(code & ORBITAL_BINARY_BITS)


def count_likely_binary_stars(group_counts: dict[int | None, int]) -> int:
    return sum(count for code, count in group_counts.items() if is_likely_binary(code))


EXOPLANET_LABEL = (
    "exoplanètes candidates\n"
    "(des planètes qui tournent autour d’autres étoiles, repérées par leur effet sur leur étoile)"
)


BLACK_HOLE_LABEL = (
    "trous noirs\n"
    "(des étoiles mortes si denses que même la lumière n’en sort pas, "
    "repérés par l’étoile qui tourne autour)"
)


def write_catalog_totals(
    path: Path,
    totals: dict[str, int],
    funnel: dict[str, int],
    *,
    qso_candidates_total: int,
    binary_stars_total: int,
    bar_rows: list[dict[str, Any]],
    source: str,
    release: Release = DR3,
    black_holes: int | None = None,
    solar_system: dict[str, int] | None = None,
) -> None:
    payload = {
        **_meta(source=source, release=release),
        "bar_rows": bar_rows,
        "rows": [
            {
                "id": "objects_total",
                "label": "Objets recensés par Gaia, dont…",
                "count": totals["objects_total"],
            },
            {
                "id": "galaxy_candidates",
                "label": "galaxies probables",
                "count": funnel["galaxy_candidates_total"],
            },
            {
                "id": "qso_candidates",
                "label": (
                    "quasars probables\n"
                    "(les quasars sont des cœurs ultra-brillants de galaxies, alimentés par un "
                    "trou noir supermassif)"
                ),
                "count": qso_candidates_total,
            },
            {
                "id": "binary_stars",
                "label": (
                    "étoiles binaires probables\n"
                    "(deux étoiles liées par la gravité, qui tournent l’une autour de l’autre)"
                ),
                "count": binary_stars_total,
            },
            {
                "id": "exoplanet_candidates",
                "label": EXOPLANET_LABEL,
                "count": EXOPLANET_CANDIDATES[release.id],
            },
        ],
    }
    if black_holes is not None:
        payload["rows"].append(
            {"id": "black_holes", "label": BLACK_HOLE_LABEL, "count": black_holes}
        )
    payload["rows"].extend(solar_system_rows(solar_system or {}))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def write_galaxy_funnel(
    path: Path, funnel: dict[str, int], *, source: str, release: Release = DR3
) -> None:
    steps = [
        (
            "galaxy_candidates_total",
            "Galaxies probables\nCelles que Gaia distingue des étoiles.",
        ),
        (
            "galaxy_candidates_with_redshift",
            (
                "Dont la distance est estimée\n"
                "Gaia ne peut estimer la distance que des galaxies assez brillantes "
                "pour qu'elle puisse bien analyser leur lumière.\n"
                "Plus leur lumière est étirée vers le rouge, plus elles sont loin."
            ),
        ),
        (
            "galaxy_candidates_with_shape",
            (
                "Dont la forme est aussi mesurée\n"
                "Gaia balaie chaque galaxie à chaque passage, sous un angle différent, et en déduit sa forme.\n"
                "Il n'y parvient que pour celles qu'il a vues assez souvent et assez nettement."
            ),
        ),
        ("galaxy_candidates_without_redshift", "Sans distance lointaine connue"),
    ]
    payload = {
        **_meta(source=source, release=release),
        "steps": [
            {"id": step_id, "label": label, "count": funnel[step_id]}
            for step_id, label in steps
            if step_id in funnel
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def object_type_display_rows(
    group_counts: dict[int | None, int],
    galaxy_candidates: int,
    qso_candidates: int,
    objects_total: int | None = None,
) -> list[dict[str, Any]]:
    """Categories for a part-to-whole strip of the catalogue.

    Binaries are the non_single_star codes with bit 0, 1 or 2 set. Galaxies and
    quasars are the published candidate counts (carved out of the non-binary
    remainder). The last row is the rest of the catalogue, taken from
    ``objects_total`` when given so the strip adds up to the headline count:
    in DR4 the flag table lists 24 million fewer rows than ``gaia_source``.
    """
    binaries = count_likely_binary_stars(group_counts)
    total = sum(group_counts.values()) if objects_total is None else objects_total
    non_binary = total - binaries
    return [
        {
            "object_type": "galaxy_candidates",
            "label": "Galaxies probables",
            "count": int(galaxy_candidates),
        },
        {
            "object_type": "qso_candidates",
            "label": "Quasars probables",
            "count": int(qso_candidates),
        },
        {
            "object_type": "binary_stars",
            "label": "Étoiles binaires probables",
            "count": int(binaries),
        },
        {
            "object_type": "other_sources",
            "label": "étoiles simples probables et autres objets",
            "count": int(non_binary - galaxy_candidates - qso_candidates),
        },
    ]


def object_type_counts_query(release: Release = DR3) -> str:
    """ADQL grouping of ``non_single_star`` codes.

    DR4 moved the flag from ``gaia_source`` to ``all_source_flags``, which lists
    all 2.8 billion sources. Only the rows also in ``gaia_source`` are counted.
    """
    release.require("catalog_counts")
    if release.id == DR3.id:
        return f"""
SELECT non_single_star, COUNT(*) AS n
FROM {release.table("gaia_source")}
GROUP BY non_single_star
""".strip()
    return f"""
SELECT non_single_star, COUNT(*) AS n
FROM {release.table("all_source_flags")}
WHERE in_gaia_source = 'true'
GROUP BY non_single_star
""".strip()


def catalog_total_query(release: Release = DR3) -> str:
    """ADQL count of every source in the main catalogue table."""
    release.require("catalog_counts")
    return f"SELECT COUNT(*) AS n FROM {release.table('gaia_source')}"


def fetch_object_type_counts_from_gaia(
    release: Release = DR3,
) -> dict[int | None, int]:
    table = run_query(object_type_counts_query(release))
    counts: dict[int | None, int] = {}
    for row in table:
        code = row["non_single_star"]
        if code is None or (hasattr(code, "mask") and code.mask):
            key = None
        else:
            key = int(code)
        counts[key] = int(row["n"])
    return counts


def fetch_catalog_total_from_gaia(release: Release = DR3) -> int:
    table = run_query(
        catalog_total_query(release),
        main_table=release.table("gaia_source"),
    )
    return int(table["n"][0])


def export_summary(processed_dir: Path, *, fetch_gaia: bool) -> dict[str, str]:
    summary_dir = processed_dir / "summary"
    source = (
        f"{DR3.table('gaia_source')} via astroquery"
        if fetch_gaia
        else "snapshot:explore_gaia_archive.ipynb"
    )

    totals = dict(SNAPSHOT_CATALOG_TOTALS)
    funnel = dict(SNAPSHOT_GALAXY_FUNNEL)
    qso_candidates_total = SNAPSHOT_QSO_PURE_SUBSAMPLE_TOTAL
    group_counts: dict[int | None, int] | None = None
    solar_system = dict(SNAPSHOT_DR3_SOLAR_SYSTEM)

    if fetch_gaia:
        try:
            totals["objects_total"] = fetch_catalog_total_from_gaia()
            group_counts = fetch_object_type_counts_from_gaia()
            totals["likely_single_stars"] = group_counts.get(
                None, 0
            ) + group_counts.get(0, 0)
            totals["binaries_astro_spectro"] = group_counts.get(3, 0)
            qso_candidates_total = count_pure_qso_candidates()
            solar_system = fetch_solar_system_counts(DR3)
        except Exception as exc:  # noqa: BLE001 — fall back to snapshot
            source = f"snapshot:explore_gaia_archive.ipynb (Gaia fetch failed: {exc})"
            group_counts = None

    if group_counts is None:
        # Approximate split from notebook totals when GROUP BY was not fetched.
        group_counts = {
            None: 0,
            0: totals["likely_single_stars"],
            3: totals["binaries_astro_spectro"],
            1: 755_472 // 2,
            2: 755_472 - 755_472 // 2,
        }
        remainder = (
            totals["objects_total"]
            - totals["likely_single_stars"]
            - totals["binaries_astro_spectro"]
        )
        if remainder > 0 and group_counts[1] + group_counts[2] != remainder:
            group_counts[1] = remainder // 2
            group_counts[2] = remainder - group_counts[1]

    object_rows = object_type_display_rows(
        group_counts,
        funnel["galaxy_candidates_total"],
        qso_candidates_total,
        totals["objects_total"],
    )
    binary_stars_total = count_likely_binary_stars(group_counts)

    write_catalog_totals(
        summary_dir / "catalog_totals.json",
        totals,
        funnel,
        qso_candidates_total=qso_candidates_total,
        binary_stars_total=binary_stars_total,
        bar_rows=object_rows,
        source=source,
        black_holes=DR3_BLACK_HOLES,
        solar_system=solar_system,
    )
    write_galaxy_funnel(summary_dir / "galaxy_funnel.json", funnel, source=source)

    return {
        "catalog_totals": "summary/catalog_totals.json",
        "galaxy_funnel": "summary/galaxy_funnel.json",
    }


# DR4 galaxy funnel. The archive's ADQL has no CASE, so each step is its own count.
# "With a shape" is a galaxy with both a redshift and a Sersic profile radius.
_GALAXY_FUNNEL_WHERE = {
    "galaxy_candidates_total": "",
    "galaxy_candidates_with_redshift": "WHERE redshift_ugc IS NOT NULL",
    "galaxy_candidates_with_shape": (
        "WHERE redshift_ugc IS NOT NULL AND radius_sersic IS NOT NULL"
    ),
}


def galaxy_funnel_queries(release: Release = DR4) -> dict[str, str]:
    """One ADQL count per galaxy funnel step."""
    release.require("catalog_counts")
    table = release.table("galaxy_candidates")
    return {
        step: f"SELECT COUNT(*) AS n FROM {table} {where}".strip()
        for step, where in _GALAXY_FUNNEL_WHERE.items()
    }


def fetch_galaxy_funnel(release: Release = DR4) -> dict[str, int]:
    funnel = {
        step: int(run_query(query)["n"][0])
        for step, query in galaxy_funnel_queries(release).items()
    }
    funnel["galaxy_candidates_without_redshift"] = (
        funnel["galaxy_candidates_total"] - funnel["galaxy_candidates_with_redshift"]
    )
    return funnel


def export_summary_live(summary_dir: Path, release: Release = DR4) -> dict[str, int]:
    """Count the catalogue on the archive and write both summary files.

    Unlike the DR3 export there is no snapshot to fall back on: a failed count
    raises, so no file carries numbers from another release.
    """
    source = (
        f"{release.table('gaia_source')}, {release.table('all_source_flags')}, "
        f"{release.table('galaxy_candidates')} and {release.table('qso_candidates')} "
        "via astroquery"
    )
    totals = {"objects_total": fetch_catalog_total_from_gaia(release)}
    group_counts = fetch_object_type_counts_from_gaia(release)
    funnel = fetch_galaxy_funnel(release)
    qso_candidates_total = count_pure_qso_candidates(release)

    write_catalog_totals(
        summary_dir / "catalog_totals.json",
        totals,
        funnel,
        qso_candidates_total=qso_candidates_total,
        binary_stars_total=count_likely_binary_stars(group_counts),
        bar_rows=object_type_display_rows(
            group_counts,
            funnel["galaxy_candidates_total"],
            qso_candidates_total,
            totals["objects_total"],
        ),
        source=source,
        release=release,
        black_holes=fetch_confirmed_count(release),
        solar_system=fetch_solar_system_counts(release),
    )
    write_galaxy_funnel(
        summary_dir / "galaxy_funnel.json", funnel, source=source, release=release
    )
    return {
        **totals,
        **funnel,
        "qso_candidates": qso_candidates_total,
        "binary_stars": count_likely_binary_stars(group_counts),
    }


QSO_REFERENCE_LABEL = (
    "quasars de référence\n"
    "(des quasars très lointains dont Gaia mesure la position, pour fixer un repère "
    "immobile dans le ciel)"
)


def reference_queries(release: Release) -> dict[str, str]:
    """Catalogue total and reference quasars: ICRF2 in DR1; in DR2, Gaia-CRF2,
    the union of the AllWISE AGN and ICRF (IERS) cross-matches."""
    release.require("catalog_total")
    total = f"SELECT COUNT(*) AS n FROM {release.table('gaia_source')}"
    if release.id == "dr1":
        icrf2 = release.table("aux_qso_icrf2_match")
        return {
            "objects_total": total,
            "qso_reference": f"SELECT COUNT(DISTINCT source_id) AS n FROM {icrf2}",
        }
    allwise = release.table("aux_allwise_agn_gdr2_cross_id")
    iers = release.table("aux_iers_gdr2_cross_id")
    return {
        "objects_total": total,
        "qso_allwise": f"SELECT COUNT(DISTINCT source_id) AS n FROM {allwise}",
        "qso_iers": f"SELECT COUNT(DISTINCT source_id) AS n FROM {iers}",
        "qso_both": (
            f"SELECT COUNT(DISTINCT a.source_id) AS n FROM {allwise} AS a "
            f"JOIN {iers} AS i ON a.source_id = i.source_id"
        ),
    }


def export_summary_reference(summary_dir: Path, release: Release) -> dict[str, int]:
    """Catalogue total and reference quasars, the only counts of DR1 and DR2."""
    counts = {
        key: int(run_query(query)["n"][0])
        for key, query in reference_queries(release).items()
    }
    total = counts["objects_total"]
    if "qso_both" in counts:
        quasars = counts["qso_allwise"] + counts["qso_iers"] - counts["qso_both"]
        frame = "Gaia-CRF2 quasars (AllWISE AGN and IERS cross-matches)"
    else:
        quasars = counts["qso_reference"]
        frame = "ICRF2 quasars"
    payload = {
        **_meta(
            source=f"{release.table('gaia_source')}, {frame} via astroquery",
            release=release,
        ),
        "bar_rows": [
            {
                "object_type": "qso_reference",
                "label": "Quasars de référence",
                "count": quasars,
            },
            {
                "id": "other_sources_all",
                "object_type": "other_sources",
                "label": "étoiles et autres objets",
                "count": total - quasars,
            },
        ],
        "rows": [
            {
                "id": "objects_total",
                "label": "Objets recensés par Gaia, dont…",
                "count": total,
            },
            {"id": "qso_reference", "label": QSO_REFERENCE_LABEL, "count": quasars},
        ],
    }
    if "solar_system" in release.extracts:
        payload["rows"].extend(solar_system_rows(fetch_solar_system_counts(release)))
    path = summary_dir / "catalog_totals.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return counts
