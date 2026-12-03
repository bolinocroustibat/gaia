"""Shared metadata and snapshot counts (validated in explore_gaia_archive.ipynb)."""

LICENSE_ID = "CC BY-NC 3.0 IGO"
LICENSE_URL = "https://www.cosmos.esa.int/web/gaia-users/license"
CREDIT = "ESA, Gaia DPAC"
# Label stored on the processed DR3 assets. Live queries use gaia_export.release.
GAIA_RELEASE = "Gaia DR3"

MAX_JSON_BYTES = 15 * 1024 * 1024

# Snapshot totals when Gaia Archive is unavailable (explore_gaia_archive.ipynb, 2026).
SNAPSHOT_CATALOG_TOTALS = {
    "objects_total": 1_811_709_771,
    "likely_single_stars": 1_810_896_084,
    "strict_galaxies_nss": 58_215,
    "likely_single_stars_positive_parallax": 1_109_514_651,
}

SNAPSHOT_GALAXY_FUNNEL = {
    "strict_galaxies_nss": 58_215,
    "strict_galaxies_with_redshift": 0,
    "strict_galaxies_nearby_parallax": 58_209,
    "galaxy_candidates_total": 4_842_342,
    "galaxy_candidates_with_redshift": 1_367_153,
    "galaxy_candidates_without_redshift": 3_475_189,
    # Surface-brightness sample ∩ UGC redshifts. Gaia DR3 documentation, Table 12.6.
    "galaxy_candidates_with_shape": 388_552,
}

# Published exoplanet candidates: the ESA Gaia DR3 candidate list (297 ids) and
# the rows of gaiadr4.gaia_exoplanet_candidates (DR4 data model, section 25.11.5).
EXOPLANET_CANDIDATES = {"dr3": 297, "dr4": 9_595}

# gaiadr3.sso_source without its 31 natural satellites, for a run without the archive.
SNAPSHOT_DR3_SOLAR_SYSTEM = {"asteroids": 158_121}

# Gaia BH1 and BH2, found in Gaia DR3 data and named by the Gaia collaboration.
DR3_BLACK_HOLES = 2

# gaiadr3.qso_candidates, Table 11 purer subsample (~95% estimated purity).
SNAPSHOT_QSO_PURE_SUBSAMPLE_TOTAL = 1_942_825

NON_SINGLE_STAR_LABELS: dict[int | None, tuple[str, str]] = {
    None: ("single_star", "Étoile seule"),
    0: ("single_star", "Étoile seule"),
    1: ("binary_astrometric", "Étoile binaire (mouvement détecté)"),
    2: ("binary_orbit", "Étoile binaire (orbite mesurée)"),
    3: ("binary_astro_spectro", "Étoile binaire (position et spectre)"),
    4: ("non_single_other", "Autre objet non isolé"),
}

GALAXY_EXPORT_FILTERS = {
    "non_single_star": 3,
    "parallax_over_error_min": 5.0,
    "parallax_min_mas": 0.01,
}
