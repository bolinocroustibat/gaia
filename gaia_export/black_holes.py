"""Dormant black holes in binaries, from the Gaia DR4 performance-verification table.

``bh_two_body_orbit`` lists every candidate the collaboration checked. Confidence
level 1 holds the confirmed black holes, each named Gaia-BHnn. Level 2 holds the
candidates still standing, level 3 the refuted ones, which are left out.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gaia_export.archive import run_query
from gaia_export.columnar import write_columnar_json
from gaia_export.companions.schema import optional_float, optional_text, source_id_text
from gaia_export.constants import CREDIT, LICENSE_ID, LICENSE_URL
from gaia_export.release import DR4, Release
from gaia_export.validate import check_file_size

BLACK_HOLES_PATH = "dr4/points/black_holes.json"
DR3_BLACK_HOLES_PATH = "dr3/points/black_holes.json"


# Values published at discovery, from Gaia DR3 astrometry and ground spectroscopy:
# El-Badry et al. 2023, MNRAS, doi:10.1093/mnras/stac3140 (BH1) and
# doi:10.1093/mnras/stad799 (BH2).
@dataclass(frozen=True)
class Discovery:
    name: str
    mass_msun: float
    distance_pc: float
    period_day: float


DR3_DISCOVERIES = (
    Discovery("Gaia BH1", 9.62, 480.0, 185.6),
    Discovery("Gaia BH2", 8.9, 1160.0, 1277.0),
)
DR3_SOURCE = (
    "Gaia BH1 and BH2 as published at discovery: El-Badry et al. 2023, MNRAS, "
    "doi:10.1093/mnras/stac3140 and doi:10.1093/mnras/stad799"
)
CONFIRMED_LEVEL = 1
CANDIDATE_LEVEL = 2
LIGHT_YEARS_PER_PARSEC = 3.261_563_777

FIELDS = [
    {"name": "source_id", "type": "string"},
    {"name": "name", "type": "string"},
    {"name": "status", "type": "string"},
    {"name": "mass_msun", "type": "number", "unit": "solMass"},
    {"name": "distance_ly", "type": "number", "unit": "ly"},
    {"name": "period_day", "type": "number", "unit": "d"},
]


def black_hole_query(release: Release = DR4) -> str:
    release.require("black_holes")
    return f"""
SELECT source_id, gaia_black_hole_name, confidence_level, m2, parallax, period
FROM {release.table("bh_two_body_orbit")}
WHERE confidence_level IN ({CONFIRMED_LEVEL}, {CANDIDATE_LEVEL})
  AND refute_reason IS NULL
""".strip()


def distance_ly(parallax_mas: float | None) -> float | None:
    if parallax_mas is None or parallax_mas <= 0:
        return None
    return 1000.0 / parallax_mas * LIGHT_YEARS_PER_PARSEC


def black_hole_record(row: Any) -> dict[str, Any]:
    level = int(row["confidence_level"])
    name = optional_text(row["gaia_black_hole_name"]).replace("Gaia-BH", "Gaia BH")
    return {
        "source_id": source_id_text(row["source_id"]),
        "name": name,
        "status": "confirmed" if level == CONFIRMED_LEVEL else "candidate",
        "mass_msun": optional_float(row["m2"]),
        "distance_ly": distance_ly(optional_float(row["parallax"])),
        "period_day": optional_float(row["period"]),
    }


def _order(record: dict[str, Any]) -> tuple[bool, int, str]:
    digits = "".join(ch for ch in record["name"] if ch.isdigit())
    return (record["status"] != "confirmed", int(digits or 0), record["source_id"])


def confirmed_count_query(release: Release = DR4) -> str:
    release.require("black_holes")
    return (
        f"SELECT COUNT(*) AS n FROM {release.table('bh_two_body_orbit')} "
        f"WHERE confidence_level = {CONFIRMED_LEVEL}"
    )


def fetch_confirmed_count(release: Release = DR4) -> int:
    return int(run_query(confirmed_count_query(release))["n"][0])


def fetch_black_holes(release: Release = DR4) -> list[dict[str, Any]]:
    table = run_query(
        black_hole_query(release), main_table=release.table("bh_two_body_orbit")
    )
    records = [black_hole_record(row) for row in table]
    records.sort(key=_order)
    return records


def axis_bounds(records: list[dict[str, Any]]) -> dict[str, list[float]]:
    placed = [r for r in records if r["mass_msun"] and r["distance_ly"]]
    distances = [r["distance_ly"] for r in placed]
    masses = [r["mass_msun"] for r in placed]
    return {
        "distance_ly": [min(distances), max(distances)],
        "mass_msun": [min(masses), max(masses)],
    }


def dr3_black_holes() -> list[dict[str, Any]]:
    return [
        {
            "source_id": "",
            "name": found.name,
            "status": "confirmed",
            "mass_msun": found.mass_msun,
            "distance_ly": found.distance_pc * LIGHT_YEARS_PER_PARSEC,
            "period_day": found.period_day,
        }
        for found in DR3_DISCOVERIES
    ]


def write_black_holes(
    path: Path,
    records: list[dict[str, Any]],
    *,
    axis: dict[str, list[float]],
    release: Release = DR4,
    label_all: bool = False,
    source: str | None = None,
) -> int:
    columns = {field["name"]: [r[field["name"]] for r in records] for field in FIELDS}
    count = write_columnar_json(
        path,
        dataset="black_holes",
        columns=columns,
        fields=FIELDS,
        extra={
            "release": release.label,
            "source": source
            or f"{DR4.table('bh_two_body_orbit')}, confidence levels 1 and 2, not refuted",
            "license": {"id": LICENSE_ID, "url": LICENSE_URL},
            "credit": CREDIT,
            "confirmed": sum(r["status"] == "confirmed" for r in records),
            "axis": axis,
            "label_all": label_all,
        },
    )
    check_file_size(path)
    return count


def confirmed_count(path: Path) -> int:
    if not path.is_file():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8")).get("confirmed", 0))
