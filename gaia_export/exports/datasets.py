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


def galaxy_space3d(
    release: Release, path: str, count: int, total: int
) -> dict[str, Any]:
    return {
        "id": "galaxy_space3d",
        "release": release.id,
        "path": path,
        "tier": "C",
        "format": "columnar",
        "label": "Où sont-elles autour de nous ?",
        "count": count,
        "tooltipFields": [
            "source_id",
            "redshift",
            "light_travel_distance_gly",
            "phot_g_mean_mag",
        ],
        "helpText": (
            f"{french_count(count)} galaxies tirées au hasard parmi les "
            f"{french_count(total)} dont Gaia estime la distance, placées en 3D "
            "autour de nous. Du bleu au rouge, leur lumière est de plus en plus "
            "décalée vers le rouge : plus elle l’est, plus la galaxie est loin.\n\n"
            "On y voit surtout ce que Gaia peut voir : les galaxies se raréfient avec "
            "la distance, et un grand vide traverse la sphère, là où le disque de la "
            "Voie lactée cache le reste de l’Univers. Les distances sont estimées à "
            "plusieurs centaines de millions d’années-lumière près : les amas et les "
            "filaments de galaxies se brouillent, étirés en direction de la Terre. "
            "Les galaxies proches, comme Andromède, n’y figurent pas."
        ),
        "sourceNote": "redshift_ugc, distance comobile (Planck 2018), échantillon aléatoire",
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
            "En observant autant d'étoiles, voit-on des familles se dégager ?\n\n"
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
        "label": "Déjà confirmées par les autres télescopes (NASA)",
        "helpText": (
            "Les planètes géantes déjà confirmées, d’après le catalogue de la NASA. "
            "Elles apparaissent en gris derrière les candidates de Gaia."
        ),
        "count": count,
        "credit": NASA_CREDIT,
        "sourceNote": "NASA Exoplanet Archive, confirmed planets (pscomppars)",
        "tooltipFields": ["pl_name", "hostname", "pl_orbsmax", "pl_orbper"],
    }


def asteroid_orbits(release: Release, path: str, count: int) -> dict[str, Any]:
    return {
        "id": "asteroid_orbits",
        "release": release.id,
        "path": path,
        "tier": "B",
        "format": "orbits",
        "label": "Où sont-ils ?",
        "helpText": (
            "En scrutant le ciel, Gaia ne voit pas que des étoiles lointaines : elle "
            "croise aussi des centaines de milliers de petits corps qui tournent autour "
            "du Soleil, comme nous. Comme ils bougent d’une observation à l’autre, Gaia "
            "peut suivre leur trajet et calculer leur orbite.\n\n"
            "Voici, vus de dessus et en mouvement, un astéroïde sur dix, pris au "
            f"hasard parmi les {french_count(count)} dont {release.label} donne la "
            "position et la vitesse. La plupart tournent dans une "
            "large ceinture "
            "entre Mars et Jupiter, d’autant plus vite qu’ils sont proches du Soleil. "
            "Mais certains voyagent en groupe : les Troyens accompagnent Jupiter, en "
            "deux essaims, l’un devant elle, l’autre derrière, sans jamais la "
            "rattraper."
        ),
        "count": count,
        "sourceNote": (
            f"{release.schema} h_state_vector, orbites à deux corps calculées à une "
            "même date, plan de l’écliptique"
        ),
    }


def asteroid_types(release: Release, path: str, count: int) -> dict[str, Any]:
    return {
        "id": "asteroid_types",
        "release": release.id,
        "path": path,
        "tier": "B",
        "format": "binned1d",
        "label": "Rochers, carbone et basalte",
        "helpText": (
            f"Voici les {french_count(count)} astéroïdes dont Gaia a analysé la "
            "lumière, selon leur distance au Soleil.\n\n"
            "Certaines distances, marquées en pointillés, sont presque vides. Un "
            "astéroïde qui y tournerait ferait un nombre de tours réglé sur celui de "
            "Jupiter, par exemple trois tours pendant qu’elle en fait un (le « 3:1 » du "
            "graphique). Il la croiserait donc toujours au même endroit, et la "
            "planète, en le tirant chaque fois dans le même sens, finirait par le "
            "chasser. "
            "Certaines bosses, elles, sont des familles : les morceaux d’un même "
            "astéroïde brisé, qui tournent encore ensemble.\n\n"
            "Leur couleur change avec la distance : rochers clairs près du Soleil, "
            "corps sombres et riches en carbone plus loin, restés presque intacts "
            "depuis la naissance du Système solaire. Côté Soleil, avant le premier "
            "creux, on trouve aussi des éclats de basalte arrachés à Vesta, l’un des "
            "plus gros astéroïdes, par un choc géant."
        ),
        "count": count,
        "sourceNote": (
            f"{release.schema} taxonomic_class et h_state_vector, demi-grand axe "
            "osculateur ; 33 classes Gaia regroupées par nos soins en types S, C, X et "
            "V d’après leur spectre de réflectance médian"
        ),
    }
