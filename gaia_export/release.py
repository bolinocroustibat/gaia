"""Gaia release schemas.

DR3 queries name ``gaiadr3`` tables. DR4 keeps most of those names and splits the
rest across ``all_source_astrometry``, ``all_source_photometry``, ``all_source_rvs``,
and ``all_source_flags``. An extract is listed on DR4 only once its columns were
checked against the DR4 TAP_SCHEMA (2 December 2026), so a DR4 run cannot relabel
a DR3 result.

``disk_stars`` stays on DR3: it filters on ``non_single_star``, which DR4 moved to
``all_source_flags``, and no chart on the site uses it.

DR2 has the columns of the HR diagram and the Milky Way sample, a catalogue
total and its asteroids. It has no non-single stars, galaxy or quasar candidates, exoplanets or
black holes.

DR1 has no colours, so no HR diagram, and parallaxes only for the two million
bright stars of TGAS (``tgas_source``), which give its Milky Way sample.
"""

from dataclasses import dataclass


class UnmappedExtract(RuntimeError):
    """An extract still assumes columns that belong to another release."""


DR3_EXTRACTS = frozenset(
    {
        "disk_stars",
        "milky_way_disk",
        "hr_diagram",
        "galaxy_distances",
        "binary_periods",
        "qso_pure",
        "catalog_counts",
        "solar_system",
        "asteroid_positions",
    }
)

DR4_EXTRACTS = frozenset(
    {
        "milky_way_disk",
        "hr_diagram",
        "galaxy_distances",
        "binary_periods",
        "qso_pure",
        "catalog_counts",
        "black_holes",
        "companions_astrometry",
        "companions_transits",
        "companions_radial",
        "prerelease_epoch",
        "solar_system",
        "asteroid_positions",
        "asteroid_types",
    }
)


DR2_EXTRACTS = frozenset(
    {"hr_diagram", "milky_way_disk", "catalog_total", "solar_system"}
)
DR1_EXTRACTS = frozenset({"milky_way_disk", "catalog_total"})


@dataclass(frozen=True, slots=True)
class Release:
    """One Gaia archive schema and the extracts that are safe to run on it."""

    id: str
    schema: str
    label: str
    extracts: frozenset[str]

    def table(self, name: str) -> str:
        """Qualified archive table, for example ``gaiadr3.gaia_source``."""
        if not name.isidentifier():
            msg = f"invalid table name {name!r}"
            raise ValueError(msg)
        return f"{self.schema}.{name}"

    def require(self, extract: str) -> None:
        """Refuse an extract whose columns have not been checked for this release."""
        if extract in self.extracts:
            return
        msg = (
            f"{extract} is not mapped for {self.label}. "
            "DR3 queries stay on gaiadr3 until their columns are checked "
            "against the split DR4 tables."
        )
        raise UnmappedExtract(msg)


DR3 = Release(
    id="dr3",
    schema="gaiadr3",
    label="Gaia DR3",
    extracts=DR3_EXTRACTS,
)
DR4 = Release(
    id="dr4",
    schema="gaiadr4",
    label="Gaia DR4",
    extracts=DR4_EXTRACTS,
)

DR2 = Release(
    id="dr2",
    schema="gaiadr2",
    label="Gaia DR2",
    extracts=DR2_EXTRACTS,
)

DR1 = Release(
    id="dr1",
    schema="gaiadr1",
    label="Gaia DR1",
    extracts=DR1_EXTRACTS,
)

_RELEASES = {DR1.id: DR1, DR2.id: DR2, DR3.id: DR3, DR4.id: DR4}


def get_release(name: str) -> Release:
    """Return the release named ``dr1``, ``dr2``, ``dr3`` or ``dr4``."""
    key = name.lower()
    if key not in _RELEASES:
        known = ", ".join(sorted(_RELEASES))
        msg = f"unknown Gaia release {name!r}; expected {known}"
        raise ValueError(msg)
    return _RELEASES[key]
