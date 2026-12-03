"""Manifest entries, one builder per chart, shared by every Gaia release.

Texts that quote a release's own numbers take them as arguments, so no release
copies another's entry.
"""

from typing import Any

from gaia_export.binaries import LABEL as BINARY_PERIODS_LABEL
from gaia_export.binaries import binary_periods_help
from gaia_export.exoplanets import NASA_CREDIT
from gaia_export.release import Release


def french_count(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def approx_millions(value: int) -> str:
    rounded = round(value / 1_000_000)
    word = "presque" if rounded * 1_000_000 > value else "plus de"
    return f"{word} {rounded} millions"


def catalog_totals(release: Release, path: str) -> dict[str, Any]:
    return {
        "id": "catalog_totals",
        "release": release.id,
        "path": path,
        "tier": "A",
        "format": "summary",
        "label": "Surtout des étoiles",
        "helpText": (
            "Presque tout ce que Gaia a recensé, ce sont des étoiles. "
            "Le reste n’en représente qu’une infime fraction."
        ),
    }


def galaxy_funnel(release: Release, path: str, total: int) -> dict[str, Any]:
    return {
        "id": "galaxy_funnel",
        "release": release.id,
        "path": path,
        "tier": "A",
        "format": "summary",
        "label": "Que sait Gaia de ces millions de galaxies ?",
        "helpText": (
            f"Pour une partie des {approx_millions(total)} de galaxies probables que "
            "Gaia a recensées, Gaia peut estimer à quelle distance elles se trouvent. "
            "Pour certaines, elle peut mesurer aussi leur forme."
        ),
    }


def galaxy_distances(release: Release, path: str, count: int) -> dict[str, Any]:
    return {
        "id": "galaxy_distances",
        "release": release.id,
        "path": path,
        "tier": "B",
        "format": "binned1d",
        "label": "À quelle distance sont-elles ?",
        "helpText": (
            f"Pour les {french_count(count)} galaxies dont la distance est estimée. "
            "Plus la barre est à droite, plus leur lumière a été étirée vers le rouge "
            "par son long voyage jusqu’à nous."
        ),
        "count": count,
        "sourceNote": "redshift_ugc, distance parcourue par la lumière (Planck 2018)",
    }


def hr_diagram(release: Release, path: str) -> dict[str, Any]:
    return {
        "id": "hr_diagram_bins",
        "release": release.id,
        "path": path,
        "tier": "B",
        "format": "binned2d",
        "label": "Trois familles d'étoiles",
        "helpText": (
            "En observant autant d'astres, voit-on des familles se dégager ?\n\n"
            "Oui ! La plupart des objets repérés par Gaia sont des étoiles. Pour chacune, "
            "quand c'est possible, elle mesure une luminosité et une couleur. En les "
            "plaçant sur un diagramme, trois groupes nets apparaissent : trois grandes "
            "familles, qui correspondent à trois stades de la vie des étoiles."
        ),
        "sourceNote": (
            f"{release.schema} absolute G magnitude for sources with a reliable parallax"
        ),
    }


def binary_periods(
    release: Release, path: str, solutions: int, binaries: int
) -> dict[str, Any]:
    return {
        "id": "binary_periods",
        "release": release.id,
        "path": path,
        "tier": "B",
        "format": "binned1d",
        "label": BINARY_PERIODS_LABEL,
        "helpText": binary_periods_help(solutions, binaries),
        "count": solutions,
        "sourceNote": f"{release.table('nss_two_body_orbit')}, période orbitale",
    }


def milky_way(release: Release, path: str, count: int) -> dict[str, Any]:
    return {
        "id": "milky_way_space3d",
        "release": release.id,
        "path": path,
        "tier": "C",
        "format": "columnar",
        "label": "Notre Galaxie",
        "count": count,
        "tooltipFields": [
            "source_id",
            "x_gc",
            "y_gc",
            "z_gc",
            "distance_pc",
            "phot_g_mean_mag",
        ],
        "helpText": (
            "En observant autant d'astres, voit-on une forme émerger ?\n\n"
            "Si l'on prend uniquement les objets dont Gaia mesure bien la distance, "
            "presque tous à moins de 12 000 années-lumière, on voit la forme de la "
            "Voie lactée, notre galaxie, émerger."
        ),
    }


_BLACK_HOLE_INTRO = (
    "Quand une étoile très massive meurt, elle peut s’effondrer en trou noir : "
    "un astre si dense que même la lumière n’en sort pas. Seul, il est invisible. "
    "Mais s’il a une étoile compagne, Gaia la voit tourner autour de… rien.\n\n"
)


def black_holes(
    release: Release, path: str, confirmed: int, candidates: int, weighed: int
) -> dict[str, Any]:
    return {
        "id": "black_holes",
        "release": release.id,
        "path": path,
        "tier": "C",
        "format": "columnar",
        "label": "Des trous noirs",
        "helpText": (
            _BLACK_HOLE_INTRO + "Avec DR4, la famille de Gaia compte désormais "
            f"{confirmed} trous noirs confirmés, plus {candidates} candidats, dont "
            f"{weighed} ont une masse estimée et figurent sur le graphique."
        ),
        "count": confirmed,
        "sourceNote": "gaiadr4.bh_two_body_orbit, masse du compagnon sombre et parallaxe",
    }


def black_holes_found_in_dr3(release: Release, path: str) -> dict[str, Any]:
    return {
        "id": "black_holes",
        "release": release.id,
        "path": path,
        "tier": "C",
        "format": "columnar",
        "label": "Des trous noirs",
        "helpText": (
            _BLACK_HOLE_INTRO + "Gaia DR3 ne publiait pas de catalogue de trous noirs. "
            "Mais 2 d’entre eux, Gaia BH1 et BH2, ont été trouvés dans ses données par "
            "la suite. Ils sont placés ici avec la masse et la distance publiées à leur "
            "découverte, en 2023."
        ),
        "count": 2,
        "sourceNote": "Gaia BH1 et BH2, El-Badry et al. 2023 (MNRAS)",
    }


def giant_orbits(path: str, count: int) -> dict[str, Any]:
    return {
        "id": "giant_orbits",
        "path": path,
        "tier": "C",
        "format": "columnar",
        "label": "À quelle distance de leur étoile ?",
        "helpText": (
            "Les planètes géantes déjà confirmées par l’ensemble des télescopes, "
            "d’après le catalogue de la NASA. On peut les comparer aux candidates de "
            "Gaia, sur le même axe. Pourquoi pas de version DR3 ? Gaia DR3 ne reposait "
            "que sur 34 mois d’observations : trop peu pour voir une planète lointaine "
            "faire un tour complet autour de son étoile. Elle n’avait publié que près "
            "de 300 candidates."
        ),
        "count": count,
        "credit": NASA_CREDIT,
        "sourceNote": "NASA Exoplanet Archive, confirmed planets (pscomppars)",
        "tooltipFields": ["pl_name", "hostname", "pl_orbsmax", "pl_orbper"],
    }
