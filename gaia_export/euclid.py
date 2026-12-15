"""Who sees what where Euclid DR1 and Gaia DR3 both looked.

Euclid DR1 covers about 1,900 deg² of the sky, Gaia the whole sky. The
comparison only makes sense on the shared area, so it runs on a sample of
fields that lie fully inside the Euclid Wide Survey footprint.

Both catalogues are read from the NASA IRSA mirror, which hosts Euclid DR1
and Gaia DR3 side by side. IRSA answers small queries in about a minute but
stalls for hours on large ones or on uploaded tables, so:

1. the fields are small circles centred on Euclid tiles, listed from the
   IRSA observation tables in one query;
2. each field costs two plain queries, its Gaia sources and its Euclid
   objects with their type;
3. the matching runs locally, with the Gaia positions moved to the Euclid
   epoch.

Every Gaia source then lands in one of three groups: matched for sure,
matched with a doubt, or seen by Gaia only. Euclid objects with no Gaia
source next to them are seen by Euclid only.
"""

import json
import math
import struct
from bisect import bisect_left, bisect_right
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime
from itertools import islice
from pathlib import Path
from typing import Any

import numpy as np

from gaia_export.constants import CREDIT, LICENSE_ID, LICENSE_URL
from gaia_export.validate import check_file_size

IRSA_TAP_URL = "https://irsa.ipac.caltech.edu/TAP"
EUCLID_MER = "euclid_dr1_mer_catalogue_wide_survey"
EUCLID_PHZ = "euclid_dr1_phz_classification_wide"
GAIA_SOURCE = "gaia_dr3_source"

EUCLID_RELEASE = "Euclid DR1"
EUCLID_CREDIT = "ESA Euclid/Euclid Consortium/NASA/DR1-2026"
EUCLID_DOI = "https://doi.org/10.57780/esa-d079c51"

# Field radius. One field covers about 0.008 deg²: about 3,000 Euclid
# objects and a few dozen Gaia sources, one minute of IRSA time.
FIELD_RADIUS_DEG = 0.05
# Fields kept per band of galactic latitude, and the bands (|b| in degrees).
FIELDS_PER_BAND = 50
LATITUDE_BANDS: tuple[tuple[float, float], ...] = (
    (15.0, 30.0),
    (30.0, 45.0),
    (45.0, 60.0),
    (60.0, 90.1),
)
# A tile centre with fewer Euclid objects is not in the Wide Survey catalogue.
MIN_EUCLID_OBJECTS = 200
# Some tiles have no PHZ classification yet: their objects would all read as
# "other". Fields with more untyped objects than this share are set aside.
MAX_UNTYPED_SHARE = 0.1
# IRSA sometimes leaves one job hanging for hours. Past this, give up on the
# field: it is not cached, so the next run tries it again.
JOB_TIMEOUT_S = 900
# Stop when this many fields fail in a row: the archive is down.
MAX_FAILURES_IN_A_ROW = 12
# Fields downloaded at the same time.
PARALLEL_FIELDS = 4

# The Euclid pipeline links a Gaia source within 0.3″ (GAIA_ID column).
PIPELINE_RADIUS_ARCSEC = 0.3
# Any other Euclid object this close to a Gaia source makes the match doubtful.
NEIGHBOUR_RADIUS_ARCSEC = 1.0
# Gaia G and Euclid I_E overlap enough that one object differs by less.
MAX_MAGNITUDE_GAP = 1.0
# DR1 observations run from spring 2024 to spring 2025.
EUCLID_EPOCH = 2024.8
GAIA_EPOCH = 2016.0

OBJECT_TYPES = ("star", "galaxy", "qso", "other")
CATEGORIES = ("gaia_only", "both_sure", "both_uncertain", "euclid_only")
GAIA_CATEGORIES = ("both_sure", "both_uncertain", "gaia_only")
REASONS = ("no_pipeline_link", "several_links", "crowded", "magnitude_gap")

LABEL = "Qui voit quoi, là où les deux télescopes ont regardé ?"
HELP = (
    "Le télescope Euclid, lancé en 2023, a publié ses premières données en "
    "novembre 2026. Il ne couvre pour l’instant qu’environ 5 % du ciel, mais "
    "il y voit des objets bien plus faibles que Gaia. On compare donc les deux "
    "catalogues uniquement là où les deux ont regardé, sur des zones tirées "
    "un peu partout dans le relevé d’Euclid.\n\n"
    "Pour chaque objet, on cherche son équivalent dans l’autre catalogue, à la "
    "même position. On le dit « sûr » quand un seul objet Euclid se trouve à "
    "cet endroit, que l’équipe d’Euclid l’a elle-même relié à Gaia, et que les "
    "deux télescopes le voient aussi brillant. Sinon, il reste un doute."
)
RECOVERY_LABEL = "Euclid retrouve-t-il les objets de Gaia ?"
RECOVERY_HELP = (
    "Les mêmes zones, vues depuis Gaia : pour chaque objet que Gaia a recensé, "
    "Euclid le retrouve-t-il ? Ici, les objets sont rangés selon le type que "
    "Gaia leur donne."
)


@dataclass(frozen=True)
class Field:
    ra: float
    dec: float
    l: float
    b: float
    radius_deg: float = FIELD_RADIUS_DEG


@dataclass
class GaiaSource:
    source_id: int
    ra: float
    dec: float
    g_mag: float | None
    object_type: str


@dataclass
class EuclidNeighbour:
    """A Euclid object close to one uploaded Gaia source."""

    source_id: int
    object_id: int
    ra: float
    dec: float
    gaia_id: int | None
    ie_mag: float | None
    object_type: str


@dataclass
class FieldTally:
    counts: dict[str, Counter[str]] = field(
        default_factory=lambda: {category: Counter() for category in CATEGORIES}
    )
    # The same Gaia sources, by the type Gaia gives them.
    gaia_counts: dict[str, Counter[str]] = field(
        default_factory=lambda: {category: Counter() for category in GAIA_CATEGORIES}
    )
    reasons: Counter[str] = field(default_factory=Counter)

    def add(self, other: "FieldTally") -> None:
        for category in CATEGORIES:
            self.counts[category].update(other.counts[category])
        for category in GAIA_CATEGORIES:
            self.gaia_counts[category].update(other.gaia_counts[category])
        self.reasons.update(other.reasons)


# --- classification ---------------------------------------------------------


def euclid_type(phz_classification: Any) -> str:
    """Map the PHZ bit flag to one type. Mixed or empty flags are ``other``.

    +1 star, +2 galaxy, +4 quasar, +8 globular cluster.
    """
    value = _optional_int(phz_classification)
    return {1: "star", 2: "galaxy", 4: "qso"}.get(value or 0, "other")


def gaia_type(star: Any, galaxy: Any, quasar: Any) -> str:
    """Gaia's DSC combined probabilities: the class above one half, else ``other``.

    DSC's ``star`` class leaves out white dwarfs and binary stars, which have
    their own classes, so a star is whatever is neither a galaxy nor a quasar.
    """
    galaxy_p = _optional_float(galaxy)
    quasar_p = _optional_float(quasar)
    stellar = (
        _optional_float(star)
        if galaxy_p is None or quasar_p is None
        else 1.0 - galaxy_p - quasar_p
    )
    probabilities = {"star": stellar, "galaxy": galaxy_p, "qso": quasar_p}
    for name, value in probabilities.items():
        if value is not None and value > 0.5:
            return name
    return "other"


def vis_magnitude(flux_ujy: Any) -> float | None:
    """AB magnitude from a flux in µJy."""
    value = _optional_float(flux_ujy)
    if value is None or value <= 0:
        return None
    return 23.9 - 2.5 * math.log10(value)


def propagate(
    ra: float,
    dec: float,
    pmra: Any,
    pmdec: Any,
    *,
    years: float = EUCLID_EPOCH - GAIA_EPOCH,
) -> tuple[float, float]:
    """Move a Gaia position by its proper motion (mas/yr, pmra includes cos δ)."""
    mu_ra = _optional_float(pmra)
    mu_dec = _optional_float(pmdec)
    if mu_ra is None or mu_dec is None:
        return ra, dec
    cos_dec = math.cos(math.radians(dec))
    new_dec = dec + mu_dec * years / 3.6e6
    new_ra = ra + (mu_ra * years / 3.6e6) / max(cos_dec, 1e-9)
    return new_ra % 360.0, new_dec


def separation_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    """Angular distance (haversine), in arcseconds."""
    phi1 = math.radians(dec1)
    phi2 = math.radians(dec2)
    dphi = phi2 - phi1
    dlam = math.radians(ra2 - ra1)
    h = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    )
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(h)))) * 3600.0


def classify_field(
    centre: Field,
    gaia: list[GaiaSource],
    neighbours: list[EuclidNeighbour],
    euclid_counts: dict[str, int],
) -> FieldTally:
    """Sort one field's objects into the four categories, by object type.

    ``gaia`` holds the field's Gaia sources at the Euclid epoch.
    ``neighbours`` holds the Euclid objects found around them.
    ``euclid_counts`` holds every Euclid object of the field, by type.

    A matched pair takes the Euclid type, which uses far more colours, in
    ``counts``; ``gaia_counts`` keeps the Gaia type of every Gaia source.
    Only the Euclid object a Gaia source is matched to leaves ``euclid_only``,
    and it is counted once even when two Gaia sources share it. A match just
    outside the field's circle still counts in ``both`` without leaving
    ``euclid_only``, a small edge effect.
    """
    tally = FieldTally()
    by_source: dict[int, list[EuclidNeighbour]] = {}
    for neighbour in neighbours:
        by_source.setdefault(neighbour.source_id, []).append(neighbour)

    involved: dict[int, str] = {}
    matched: set[int] = set()
    for source in gaia:
        near = [
            neighbour
            for neighbour in by_source.get(source.source_id, [])
            if separation_arcsec(source.ra, source.dec, neighbour.ra, neighbour.dec)
            <= NEIGHBOUR_RADIUS_ARCSEC
        ]
        if not near:
            tally.counts["gaia_only"][source.object_type] += 1
            tally.gaia_counts["gaia_only"][source.object_type] += 1
            continue

        links = [n for n in near if n.gaia_id == source.source_id]
        primary = (
            links[0]
            if len(links) == 1
            else min(
                near,
                key=lambda n: separation_arcsec(source.ra, source.dec, n.ra, n.dec),
            )
        )
        reasons: list[str] = []
        if not links:
            reasons.append("no_pipeline_link")
        elif len(links) > 1:
            reasons.append("several_links")
        if len(near) > 1:
            reasons.append("crowded")
        if (
            source.g_mag is not None
            and primary.ie_mag is not None
            and abs(source.g_mag - primary.ie_mag) > MAX_MAGNITUDE_GAP
        ):
            reasons.append("magnitude_gap")

        category = "both_uncertain" if reasons else "both_sure"
        if primary.object_id not in matched:
            matched.add(primary.object_id)
            tally.counts[category][primary.object_type] += 1
            if _inside(centre, primary.ra, primary.dec):
                involved[primary.object_id] = primary.object_type
        tally.gaia_counts[category][source.object_type] += 1
        tally.reasons.update(reasons)

    taken = Counter(involved.values())
    for object_type in OBJECT_TYPES:
        left = euclid_counts.get(object_type, 0) - taken[object_type]
        if left > 0:
            tally.counts["euclid_only"][object_type] += left
    return tally


def _inside(centre: Field, ra: float, dec: float) -> bool:
    return (
        separation_arcsec(centre.ra, centre.dec, ra, dec) <= centre.radius_deg * 3600.0
    )


# --- fields -----------------------------------------------------------------


@dataclass
class EuclidObject:
    object_id: int
    ra: float
    dec: float
    gaia_id: int | None
    ie_mag: float | None
    object_type: str


def find_neighbours(
    gaia: list[GaiaSource], euclid: list[EuclidObject]
) -> list[EuclidNeighbour]:
    """Euclid objects within ``NEIGHBOUR_RADIUS_ARCSEC`` of each Gaia source."""
    radius_deg = NEIGHBOUR_RADIUS_ARCSEC / 3600.0
    by_dec = sorted(euclid, key=lambda e: e.dec)
    decs = [e.dec for e in by_dec]
    found: list[EuclidNeighbour] = []
    for source in gaia:
        start = bisect_left(decs, source.dec - radius_deg)
        stop = bisect_right(decs, source.dec + radius_deg)
        for e in by_dec[start:stop]:
            separation = separation_arcsec(source.ra, source.dec, e.ra, e.dec)
            if separation <= NEIGHBOUR_RADIUS_ARCSEC:
                found.append(
                    EuclidNeighbour(
                        source.source_id,
                        e.object_id,
                        e.ra,
                        e.dec,
                        e.gaia_id,
                        e.ie_mag,
                        e.object_type,
                    )
                )
    return found


# --- fields -----------------------------------------------------------------


def in_band(centre: Field, band: tuple[float, float]) -> bool:
    low, high = band
    return low <= abs(centre.b) < high


def ewkb_point(value: Any) -> tuple[float, float]:
    """(ra, dec) from a PostGIS EWKB point in hex, as IRSA returns ``pt``."""
    raw = bytes.fromhex(str(value))
    order = "<" if raw[0] == 1 else ">"
    (kind,) = struct.unpack(f"{order}I", raw[1:5])
    offset = 9 if kind & 0x20000000 else 5  # skip the SRID when present
    ra, dec = struct.unpack(f"{order}dd", raw[offset : offset + 16])
    return ra % 360.0, dec


def tile_fields(rows: list[tuple[str, float, float]]) -> list[Field]:
    """One field per Euclid tile, away from the Galactic plane.

    ``rows`` holds (tile id, ra, dec); a tile appears once per instrument.
    """
    from astropy import units as u
    from astropy.coordinates import SkyCoord

    tiles: dict[str, tuple[float, float]] = {}
    for tile, ra, dec in rows:
        tiles.setdefault(tile, (ra, dec))
    if not tiles:
        return []
    keys = sorted(tiles)
    sky = SkyCoord(
        ra=[tiles[k][0] for k in keys] * u.deg,
        dec=[tiles[k][1] for k in keys] * u.deg,
    ).galactic
    lowest = min(band[0] for band in LATITUDE_BANDS)
    return [
        Field(ra=tiles[k][0], dec=tiles[k][1], l=float(lon), b=float(lat))
        for k, lon, lat in zip(keys, sky.l.deg, sky.b.deg, strict=True)
        if abs(lat) >= lowest
    ]


def spread_order(candidates: list[Field]) -> Iterator[Field]:
    """Fields one by one, each the farthest from those already given."""
    left = sorted(candidates, key=lambda f: (f.ra, f.dec))
    if not left:
        return
    current = left.pop(0)
    nearest = [math.inf] * len(left)
    while True:
        yield current
        if not left:
            return
        for index, f in enumerate(left):
            distance = separation_arcsec(f.ra, f.dec, current.ra, current.dec)
            nearest[index] = min(nearest[index], distance)
        best = max(range(len(left)), key=nearest.__getitem__)
        current = left.pop(best)
        nearest.pop(best)


# --- queries ----------------------------------------------------------------


def _circle(centre: Field, radius_deg: float | None = None) -> str:
    radius = centre.radius_deg if radius_deg is None else radius_deg
    return f"CIRCLE('ICRS', {centre.ra:.6f}, {centre.dec:.6f}, {radius:.6f})"


_NOT_SPURIOUS = "(m.spurious_flag IS NULL OR m.spurious_flag = 0)"


def tile_query() -> str:
    """Centre of every Euclid DR1 tile, from its stacked VIS image."""
    return """
SELECT o.observationid, p.pt
FROM euclid.observation_euclid_dr1 AS o
JOIN euclid.plane_euclid_dr1 AS p ON p.obsid = o.obsid
WHERE p.calibrationlevel = 3 AND p.energy_bandpassname = 'I'
""".strip()


def gaia_field_query(centre: Field) -> str:
    return f"""
SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag,
       classprob_dsc_combmod_star, classprob_dsc_combmod_galaxy,
       classprob_dsc_combmod_quasar
FROM {GAIA_SOURCE}
WHERE CONTAINS(POINT('ICRS', ra, dec), {_circle(centre)}) = 1
""".strip()


def euclid_field_query(centre: Field) -> str:
    """Every Euclid object of the field and a margin, with its PHZ flag.

    The margin keeps the neighbours of Gaia sources at the very edge.
    """
    radius = centre.radius_deg + 2 * NEIGHBOUR_RADIUS_ARCSEC / 3600.0
    return f"""
SELECT m.object_id, m.ra, m.dec, m.gaia_id, m.flux_vis_psf,
       c.phz_classification AS phz
FROM {EUCLID_MER} AS m
LEFT JOIN {EUCLID_PHZ} AS c ON c.object_id = m.object_id
WHERE CONTAINS(POINT('ICRS', m.ra, m.dec), {_circle(centre, radius)}) = 1
  AND {_NOT_SPURIOUS}
""".strip()


# --- archive ----------------------------------------------------------------


class EuclidArchiveError(RuntimeError):
    """IRSA rejected a job or could not be reached."""


def _service() -> Any:
    # pyvo comes with astroquery, which requires it.
    import pyvo

    return pyvo.dal.TAPService(IRSA_TAP_URL)


def run_irsa(query: str, *, timeout_s: float = JOB_TIMEOUT_S) -> Any:
    """Run one async IRSA job and return an astropy table."""
    job = None
    try:
        job = _service().submit_job(query, maxrec=2_000_000)
        job.run()
        try:
            job.wait(phases=["COMPLETED", "ERROR", "ABORTED"], timeout=timeout_s)
        except Exception as exc:
            _abort(job)
            msg = f"IRSA job {job.url} did not finish within {timeout_s:.0f} s"
            raise EuclidArchiveError(msg) from exc
        if job.phase not in ("COMPLETED", "ERROR", "ABORTED"):
            _abort(job)
            msg = f"IRSA job {job.url} did not finish within {timeout_s:.0f} s"
            raise EuclidArchiveError(msg)
        if job.phase != "COMPLETED":
            summary = job.job.errorsummary
            detail = getattr(summary, "message", None) or summary
            msg = f"IRSA job {job.url} {job.phase}: {detail}"
            raise EuclidArchiveError(msg)
        table = job.fetch_result().to_table()
        job.delete()
        return table
    except EuclidArchiveError:
        raise
    except Exception as exc:
        msg = f"IRSA request failed: {exc}"
        raise EuclidArchiveError(msg) from exc


def _abort(job: Any) -> None:
    try:
        job.abort()
        job.delete()
    except Exception as exc:  # noqa: BLE001 - best effort, the job may be gone
        print(f"Could not cancel IRSA job {job.url}: {exc}")


def _read_cache(path: Path) -> Any:
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def _write_cache(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def fetch_tiles(cache_dir: Path) -> list[Field]:
    """Candidate fields, one per Euclid tile, cached after the first query."""
    cache = cache_dir / "tiles.json"
    cached = _read_cache(cache)
    if cached is None:
        cached = []
        for row in run_irsa(tile_query()):
            ra, dec = ewkb_point(row["pt"])
            tile = str(row["observationid"]).split("_", 1)[0]
            cached.append([tile, ra, dec])
        _write_cache(cache, cached)
    return tile_fields([(str(tile), float(ra), float(dec)) for tile, ra, dec in cached])


def _field_cache(centre: Field, cache_dir: Path) -> Path:
    return (
        cache_dir
        / f"field_{centre.ra:.4f}_{centre.dec:+.4f}_r{centre.radius_deg:g}_v2.json"
    )


def fetch_field(centre: Field, cache_dir: Path) -> dict[str, Any]:
    """Download one field's rows and match them, or read them from the cache.

    The cache keeps the matched result only: Gaia sources, their Euclid
    neighbours and the Euclid counts by type inside the field.
    """
    cache = _field_cache(centre, cache_dir)
    cached = _read_cache(cache)
    if cached is not None:
        return cached

    gaia: list[GaiaSource] = []
    for row in run_irsa(gaia_field_query(centre)):
        ra, dec = propagate(
            float(row["ra"]), float(row["dec"]), row["pmra"], row["pmdec"]
        )
        gaia.append(
            GaiaSource(
                int(row["source_id"]),
                ra,
                dec,
                _optional_float(row["phot_g_mean_mag"]),
                gaia_type(
                    row["classprob_dsc_combmod_star"],
                    row["classprob_dsc_combmod_galaxy"],
                    row["classprob_dsc_combmod_quasar"],
                ),
            )
        )
    gaia_rows = [
        {
            "source_id": g.source_id,
            "ra": g.ra,
            "dec": g.dec,
            "g_mag": g.g_mag,
            "type": g.object_type,
        }
        for g in gaia
    ]

    rows = run_irsa(euclid_field_query(centre))
    untyped = {int(row["object_id"]) for row in rows if _masked(row["phz"])}
    euclid = [
        EuclidObject(
            int(row["object_id"]),
            float(row["ra"]),
            float(row["dec"]),
            _optional_int(row["gaia_id"]),
            vis_magnitude(row["flux_vis_psf"]),
            euclid_type(row["phz"]),
        )
        for row in rows
    ]
    if len({e.object_id for e in euclid}) != len(euclid):
        msg = (
            f"Field {centre.ra:.3f} {centre.dec:+.3f}: the type join repeats "
            "Euclid objects (object_id is only unique within a tile)"
        )
        raise EuclidArchiveError(msg)

    inside = [e for e in euclid if _inside(centre, e.ra, e.dec)]
    payload = {
        "field": {"ra": centre.ra, "dec": centre.dec, "l": centre.l, "b": centre.b},
        "gaia": gaia_rows,
        "euclid_counts": dict(Counter(e.object_type for e in inside)),
        "euclid_untyped": sum(e.object_id in untyped for e in inside),
        "neighbours": [
            {
                "source_id": n.source_id,
                "object_id": n.object_id,
                "ra": n.ra,
                "dec": n.dec,
                "gaia_id": n.gaia_id,
                "ie_mag": n.ie_mag,
                "type": n.object_type,
            }
            for n in find_neighbours(gaia, euclid)
        ],
    }
    _write_cache(cache, payload)
    return payload


def tally_cached_field(centre: Field, payload: dict[str, Any]) -> FieldTally:
    gaia = [
        GaiaSource(g["source_id"], g["ra"], g["dec"], g["g_mag"], g["type"])
        for g in payload["gaia"]
    ]
    neighbours = [
        EuclidNeighbour(
            n["source_id"],
            n["object_id"],
            n["ra"],
            n["dec"],
            n["gaia_id"],
            n["ie_mag"],
            n["type"],
        )
        for n in payload["neighbours"]
    ]
    return classify_field(centre, gaia, neighbours, payload["euclid_counts"])


# --- output -----------------------------------------------------------------


def field_area_deg2(fields: list[Field]) -> float:
    """Spherical-cap area of the fields, in deg²."""
    total_sr = sum(
        2 * math.pi * (1 - math.cos(math.radians(f.radius_deg))) for f in fields
    )
    return total_sr * (180.0 / math.pi) ** 2


def summary_payload(fields: list[Field], tally: FieldTally) -> dict[str, Any]:
    rows = [
        {
            "id": object_type,
            "counts": {
                category: int(tally.counts[category][object_type])
                for category in CATEGORIES
            },
        }
        for object_type in OBJECT_TYPES
    ]
    gaia_rows = [
        {
            "id": object_type,
            "counts": {
                category: int(tally.gaia_counts[category][object_type])
                for category in GAIA_CATEGORIES
            },
        }
        for object_type in OBJECT_TYPES
    ]
    return {
        "release": f"{EUCLID_RELEASE} × Gaia DR3",
        "generated_at": datetime.now(UTC).isoformat(),
        "source": (
            f"IRSA TAP: {EUCLID_MER}, {EUCLID_PHZ}, {GAIA_SOURCE}. "
            f"{len(fields)} fields of {FIELD_RADIUS_DEG}° radius inside the "
            "Euclid Wide Survey."
        ),
        "license": {"id": LICENSE_ID, "url": LICENSE_URL},
        "credit": f"{EUCLID_CREDIT} · {CREDIT}",
        "doi": EUCLID_DOI,
        "match": {
            "pipeline_radius_arcsec": PIPELINE_RADIUS_ARCSEC,
            "neighbour_radius_arcsec": NEIGHBOUR_RADIUS_ARCSEC,
            "max_magnitude_gap": MAX_MAGNITUDE_GAP,
            "euclid_epoch": EUCLID_EPOCH,
        },
        "area_deg2": round(field_area_deg2(fields), 3),
        "fields": [
            {"ra": round(f.ra, 4), "dec": round(f.dec, 4), "b": round(f.b, 2)}
            for f in fields
        ],
        "field_radius_deg": FIELD_RADIUS_DEG,
        "categories": list(CATEGORIES),
        "rows": rows,
        "gaia_rows": gaia_rows,
        "uncertain_reasons": {reason: int(tally.reasons[reason]) for reason in REASONS},
    }


def write_crossmatch(path: Path, payload: dict[str, Any]) -> int:
    """Write the summary. Returns how many objects it counts."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    check_file_size(path)
    return crossmatch_total(payload)


def crossmatch_total(payload: dict[str, Any]) -> int:
    return sum(sum(row["counts"].values()) for row in payload.get("rows", []))


def crossmatch_count(path: Path) -> int:
    if not path.is_file():
        return 0
    return crossmatch_total(json.loads(path.read_text(encoding="utf-8")))


def manifest_entries(path: Path, relative: str) -> list[dict[str, Any]]:
    """Manifest entries for both charts, once the summary exists."""
    count = crossmatch_count(path)
    if not count:
        return []
    common = {
        "path": relative,
        "tier": "A",
        "format": "summary",
        "count": count,
        "credit": f"{EUCLID_CREDIT} · {CREDIT}",
        "sourceNote": f"Euclid DR1 MER + PHZ, Gaia DR3, IRSA ({EUCLID_DOI})",
    }
    return [
        {
            "id": "euclid_overlap",
            "label": LABEL,
            "helpText": HELP,
            **common,
        },
        {
            "id": "euclid_recovery",
            "label": RECOVERY_LABEL,
            "helpText": RECOVERY_HELP,
            **common,
        },
    ]


def in_survey(payload: dict[str, Any]) -> bool:
    """Inside the Wide Survey catalogue, with the PHZ types available."""
    total = sum(payload["euclid_counts"].values())
    untyped = payload.get("euclid_untyped", total)
    return total >= MIN_EUCLID_OBJECTS and untyped <= MAX_UNTYPED_SHARE * total


def _try_field(centre: Field, cache_dir: Path) -> dict[str, Any] | None:
    try:
        return fetch_field(centre, cache_dir)
    except EuclidArchiveError as exc:
        print(f"Euclid field {centre.ra:.3f} {centre.dec:+.3f} skipped: {exc}")
        return None


def fetch_band(
    candidates: list[Field], cache_dir: Path, per_band: int = FIELDS_PER_BAND
) -> list[tuple[Field, dict[str, Any]]]:
    """Up to ``per_band`` fields inside the Wide Survey, spread over the band.

    Tiles are tried in spread order, a few at a time. A tile centre with too
    few Euclid objects lies outside the Wide Survey catalogue and is skipped.
    """
    order = spread_order(candidates)
    kept: list[tuple[Field, dict[str, Any]]] = []
    failures = 0
    with ThreadPoolExecutor(PARALLEL_FIELDS) as pool:
        while len(kept) < per_band:
            batch = list(islice(order, per_band - len(kept)))
            if not batch:
                break
            payloads = pool.map(lambda centre: _try_field(centre, cache_dir), batch)
            for centre, payload in zip(batch, payloads, strict=True):
                if payload is None:
                    failures += 1
                    continue
                failures = 0
                if in_survey(payload) and len(kept) < per_band:
                    kept.append((centre, payload))
            if failures >= MAX_FAILURES_IN_A_ROW:
                msg = f"{failures} Euclid fields failed in a row"
                raise EuclidArchiveError(msg)
    return kept


def export_euclid_crossmatch(path: Path, cache_dir: Path) -> int:
    """Fetch the sample fields from IRSA and write the summary."""
    candidates = fetch_tiles(cache_dir)
    fields: list[Field] = []
    total = FieldTally()
    for band in LATITUDE_BANDS:
        in_this_band = [f for f in candidates if in_band(f, band)]
        kept = fetch_band(in_this_band, cache_dir)
        gaia_count = sum(len(payload["gaia"]) for _, payload in kept)
        print(
            f"Euclid |b| {band[0]:g}–{band[1]:g}°: {len(kept)} fields "
            f"from {len(in_this_band):,} tiles, {gaia_count:,} Gaia sources"
        )
        for centre, payload in kept:
            fields.append(centre)
            total.add(tally_cached_field(centre, payload))
    if not fields:
        msg = "No Euclid tile lies inside the Wide Survey catalogue"
        raise EuclidArchiveError(msg)
    count = write_crossmatch(path, summary_payload(fields, total))
    print(f"Euclid × Gaia: {count:,} objects in {len(fields)} fields")
    return count


# --- helpers ----------------------------------------------------------------


def _masked(value: Any) -> bool:
    return value is None or value is np.ma.masked or bool(np.ma.is_masked(value))


def _optional_float(value: Any) -> float | None:
    if _masked(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _optional_int(value: Any) -> int | None:
    """An integer, kept exact: Gaia source ids do not fit in a float."""
    if _masked(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    number = _optional_float(value)
    return None if number is None else int(number)
