"""Where Gaia's asteroids are, seen from above, and what they are made of.

``h_state_vector`` is a heliocentric position (au) and velocity (au/day) in the
equatorial ICRF frame, each at its own epoch, in TCB days from J2010.0. Every
orbit is moved to one shared date with a two-body Kepler solution, then turned
into the plane of the ecliptic, so the belt is seen face-on.

DR4 sorts asteroids into 33 unnamed classes by clustering their reflectance
spectra. Each class is put in one of four groups from its median spectrum, in
a sample of about 14,000 asteroids: the slope from 520 to 730 nm and the drop
at 400 nm split red, rocky S types from flat, carbon-rich C types (blue B types
included), X types sit in between, and a band near 900 nm marks the basaltic V
types of Vesta's family. The split holds up on their orbits: S types lead the
inner belt, C types the outer one, and 83% of the two main V classes lie
between 2.25 and 2.5 au, where Vesta is.
"""

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from gaia_export.archive import run_query
from gaia_export.constants import CREDIT, LICENSE_ID, LICENSE_URL
from gaia_export.release import Release

GM_SUN = 0.01720209895**2
OBLIQUITY = np.radians(23.439291)
J2010_JD = 2455197.5

POSITION_EXTENT = 6.0
ORBIT_SAMPLE = 25_000

TYPE_A = (2.0, 3.4)
TYPE_A_STEP = 0.01

# Two families that make a bump of their own, from the DR4 proper elements
# (asteroid_family_proper_elements): 5th to 95th percentile of proper semi-major
# axis of the members of 158 Koronis and 221 Eos.
FAMILIES = (
    {"name": "Koronis", "members": 5036, "from_au": 2.84, "to_au": 2.95},
    {"name": "Éos", "members": 9390, "from_au": 2.97, "to_au": 3.17},
)

TYPE_GROUPS = {
    "s": (2, 3, 4, 5, 6, 11, 12, 13, 17, 20, 26, 27, 32),
    "c": (1, 7, 8, 9, 10, 16, 22, 23, 24, 25, 28, 29),
    "x": (14, 15, 18, 21, 30),
    "v": (19, 31, 33),
}

PLANETS = ("earth", "mars", "jupiter")


def positions_query(release: Release) -> str:
    release.require("asteroid_positions")
    if release.id == "dr4":
        return (
            "SELECT epoch_state_vector AS epoch, h_state_vector AS sv "
            f"FROM {release.table('sso_source')} "
            "WHERE type IN (3, 5) AND h_state_vector IS NOT NULL"
        )
    return (
        "SELECT osc_epoch AS epoch, h_state_vector AS sv "
        f"FROM {release.table('sso_orbits')} WHERE h_state_vector IS NOT NULL"
    )


def types_query(release: Release) -> str:
    release.require("asteroid_types")
    return (
        "SELECT taxonomic_class AS cls, h_state_vector AS sv "
        f"FROM {release.table('sso_source')} WHERE type IN (3, 5) "
        "AND taxonomic_class IS NOT NULL AND h_state_vector IS NOT NULL"
    )


def _vector(value: Any) -> np.ndarray:
    if isinstance(value, str):
        return np.array(value.strip("()").split(","), dtype=float)
    return np.asarray(value, dtype=float)


def fetch_state_vectors(release: Release) -> tuple[np.ndarray, np.ndarray]:
    """Epochs (days from J2010.0) and state vectors, one row per asteroid."""
    table = run_query(positions_query(release))
    states = np.array([_vector(value) for value in table["sv"]])
    return np.asarray(table["epoch"], dtype=float), states


def fetch_typed_states(release: Release) -> tuple[np.ndarray, np.ndarray]:
    """Taxonomic class and state vector of every asteroid that has both."""
    table = run_query(types_query(release))
    states = np.array([_vector(value) for value in table["sv"]])
    return np.asarray(table["cls"], dtype=int), states


def semi_major_axis(states: np.ndarray) -> np.ndarray:
    """Osculating semi-major axis (au); negative for an unbound orbit."""
    r = np.linalg.norm(states[:, :3], axis=1)
    v2 = np.sum(states[:, 3:6] ** 2, axis=1)
    return 1 / (2 / r - v2 / GM_SUN)


def _solve_kepler(mean: np.ndarray, e: np.ndarray) -> np.ndarray:
    anomaly = np.where(e < 0.8, mean, np.pi)
    for _ in range(30):
        step = (anomaly - e * np.sin(anomaly) - mean) / (1 - e * np.cos(anomaly))
        anomaly -= step
        if np.max(np.abs(step)) < 1e-12:
            break
    return anomaly


def orbital_elements(
    states: np.ndarray, epochs: np.ndarray, target: float
) -> dict[str, np.ndarray]:
    """Two-body elements of each orbit, with its mean anomaly at ``target``.

    ``p`` points to perihelion and ``q`` a quarter turn ahead, both unit vectors
    in the frame of ``states``. ``a`` is NaN for an unbound orbit.
    """
    r = states[:, :3]
    v = states[:, 3:6]
    r_norm = np.linalg.norm(r, axis=1)
    v2 = np.sum(v * v, axis=1)
    energy = v2 / 2 - GM_SUN / r_norm
    bound = energy < 0
    a = np.where(bound, -GM_SUN / (2 * np.where(bound, energy, -1)), np.nan)

    h = np.cross(r, v)
    e_vec = np.cross(v, h) / GM_SUN - r / r_norm[:, None]
    e = np.linalg.norm(e_vec, axis=1)
    # Near-circular orbits: measure angles from the current position instead.
    p_axis = np.where((e > 1e-10)[:, None], e_vec, r)
    p_axis /= np.linalg.norm(p_axis, axis=1)[:, None]
    q_axis = np.cross(h, p_axis)
    q_axis /= np.linalg.norm(q_axis, axis=1)[:, None]

    x = np.sum(r * p_axis, axis=1)
    y = np.sum(r * q_axis, axis=1)
    b = a * np.sqrt(np.clip(1 - e * e, 0, None))
    eccentric = np.arctan2(y / np.where(b > 0, b, 1), x / a + e)
    mean = eccentric - e * np.sin(eccentric)
    motion = np.sqrt(GM_SUN / a**3)
    return {
        "a": a,
        "e": e,
        "mean": np.mod(mean + motion * (target - epochs), 2 * np.pi),
        "p": p_axis,
        "q": q_axis,
    }


def propagate(states: np.ndarray, epochs: np.ndarray, target: float) -> np.ndarray:
    """Positions (au) at ``target`` of bound two-body orbits; NaN if unbound."""
    orbit = orbital_elements(states, epochs, target)
    a, e = orbit["a"], orbit["e"]
    later = _solve_kepler(orbit["mean"], e)
    x_later = a * (np.cos(later) - e)
    y_later = a * np.sqrt(np.clip(1 - e * e, 0, None)) * np.sin(later)
    return x_later[:, None] * orbit["p"] + y_later[:, None] * orbit["q"]


def to_ecliptic(positions: np.ndarray) -> np.ndarray:
    """Turn equatorial coordinates into ecliptic ones."""
    cos, sin = np.cos(OBLIQUITY), np.sin(OBLIQUITY)
    x, y, z = positions[:, 0], positions[:, 1], positions[:, 2]
    return np.column_stack((x, cos * y + sin * z, -sin * y + cos * z))


def planet_states(target: float) -> np.ndarray:
    """Heliocentric equatorial state vectors (au, au/day) of Earth, Mars and
    Jupiter on that date, one row each in ``PLANETS`` order."""
    from astropy.coordinates import get_body_barycentric_posvel
    from astropy.time import Time

    time = Time(J2010_JD + target, format="jd", scale="tdb")
    sun_r, sun_v = get_body_barycentric_posvel("sun", time)
    rows = []
    for name in PLANETS:
        r, v = get_body_barycentric_posvel(name, time)
        rows.append(
            np.concatenate(
                (
                    (r - sun_r).xyz.to_value("au"),
                    (v - sun_v).xyz.to_value("au/day"),
                )
            )
        )
    return np.array(rows)


def target_epoch(epochs: np.ndarray) -> float:
    """The median epoch, rounded to a day: the least propagation overall."""
    return float(np.round(np.median(epochs[epochs > 0])))


def _date(target: float) -> str:
    from astropy.time import Time

    return Time(J2010_JD + target, format="jd", scale="tdb").to_datetime().date()


def _meta(*, source: str, release: Release) -> dict[str, Any]:
    return {
        "release": release.label,
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source,
        "license": {"id": LICENSE_ID, "url": LICENSE_URL},
        "credit": CREDIT,
    }


def _write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )


def asteroid_count(path: Path) -> int:
    if not path.is_file():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8")).get("asteroids", 0))


def asteroid_shown(path: Path) -> int:
    return int(json.loads(path.read_text(encoding="utf-8"))["shown"])


def _orbit_columns(
    states: np.ndarray, epochs: np.ndarray, target: float
) -> dict[str, np.ndarray]:
    orbit = orbital_elements(states, epochs, target)
    p = to_ecliptic(orbit["p"])
    q = to_ecliptic(orbit["q"])
    return {
        "a": orbit["a"],
        "e": orbit["e"],
        "m": orbit["mean"],
        "px": p[:, 0],
        "py": p[:, 1],
        "qx": q[:, 0],
        "qy": q[:, 1],
    }


def _rounded(columns: dict[str, np.ndarray]) -> dict[str, list[float]]:
    return {name: np.round(values, 4).tolist() for name, values in columns.items()}


def write_asteroid_orbits(
    path: Path, epochs: np.ndarray, states: np.ndarray, *, release: Release
) -> int:
    """A random sample of orbits, seen from above, for the page to animate.

    Each orbit gives its semi-major axis ``a``, eccentricity ``e``, mean
    anomaly ``m`` on ``date``, and the ecliptic x, y of its perihelion (``px``,
    ``py``) and quarter-turn (``qx``, ``qy``) unit vectors.
    """
    target = target_epoch(epochs)
    columns = _orbit_columns(states, epochs, target)
    aphelion = columns["a"] * (1 + columns["e"])
    kept = np.flatnonzero(np.isfinite(columns["a"]) & (aphelion < POSITION_EXTENT))
    rng = np.random.default_rng(0)
    sample = np.sort(rng.choice(kept, size=min(ORBIT_SAMPLE, kept.size), replace=False))
    planets = _orbit_columns(
        planet_states(target), np.full(len(PLANETS), target), target
    )
    _write(
        path,
        {
            **_meta(
                source=(
                    f"{positions_query(release)}; two-body elements of a random "
                    f"sample of {sample.size} orbits on one date, in the ecliptic plane"
                ),
                release=release,
            ),
            "date": str(_date(target)),
            "extent_au": POSITION_EXTENT,
            "planets": {"id": list(PLANETS), **_rounded(planets)},
            "columns": _rounded(
                {name: values[sample] for name, values in columns.items()}
            ),
            "shown": int(sample.size),
            "asteroids": int(kept.size),
        },
    )
    return int(kept.size)


def write_asteroid_types(
    path: Path, classes: np.ndarray, states: np.ndarray, *, release: Release
) -> int:
    edges = np.arange(TYPE_A[0], TYPE_A[1] + TYPE_A_STEP / 2, TYPE_A_STEP)
    a = semi_major_axis(states)
    series = []
    for group, members in TYPE_GROUPS.items():
        counts, _ = np.histogram(a[np.isin(classes, members)], bins=edges)
        series.append({"id": group, "counts": counts.astype(np.int64).tolist()})
    shown = sum(sum(item["counts"]) for item in series)
    _write(
        path,
        {
            **_meta(
                source=(
                    f"{types_query(release)}; osculating semi-major axis; 33 "
                    "taxonomic classes grouped into S, C, X and V types from their "
                    "median reflectance spectra"
                ),
                release=release,
            ),
            "x": {"id": "a_au", "unit": "au", "edges": edges.round(4).tolist()},
            "series": series,
            "families": list(FAMILIES),
            "asteroids": int(shown),
        },
    )
    return int(shown)
