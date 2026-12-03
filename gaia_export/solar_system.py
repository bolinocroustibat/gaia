"""Asteroids and comets of the Solar System whose orbits Gaia measured.

DR4 ``sso_source.type``: 2 natural satellite, 3 asteroid, 4 comet, 5 new object
named ``Gaia-DR4SSO-…``, an asteroid without designation. DR3 has no ``type``
column: its 31 natural satellites are the named objects without an MPC number.
DR2 lists numbered asteroids only, and DR1 has no Solar System objects.
"""

from typing import Any

from gaia_export.archive import run_query
from gaia_export.release import Release

ASTEROIDS_LABEL = (
    "astéroïdes\n"
    "(des petits corps rocheux qui tournent autour du Soleil, "
    "dont Gaia a mesuré la trajectoire)"
)
COMETS_LABEL = (
    "comètes\n(des corps de glace et de poussière venus des confins du Système solaire)"
)
_LABELS = {"asteroids": ASTEROIDS_LABEL, "comets": COMETS_LABEL}


def solar_system_queries(release: Release) -> dict[str, str]:
    """One ADQL count per kind of object, asteroids first."""
    release.require("solar_system")
    table = release.table("sso_source")
    if release.id == "dr4":
        return {
            "asteroids": f"SELECT COUNT(*) AS n FROM {table} WHERE type IN (3, 5)",
            "comets": f"SELECT COUNT(*) AS n FROM {table} WHERE type = 4",
        }
    if release.id == "dr3":
        return {
            "asteroids": (
                f"SELECT COUNT(*) AS n FROM {table} "
                "WHERE number_mp > 0 OR denomination LIKE 'Gaia-DR3SSO-%'"
            )
        }
    return {"asteroids": f"SELECT COUNT(*) AS n FROM {table}"}


def fetch_solar_system_counts(release: Release) -> dict[str, int]:
    return {
        kind: int(run_query(query)["n"][0])
        for kind, query in solar_system_queries(release).items()
    }


def solar_system_rows(counts: dict[str, int]) -> list[dict[str, Any]]:
    return [
        {"id": kind, "label": _LABELS[kind], "count": count}
        for kind, count in counts.items()
        if count > 0
    ]
