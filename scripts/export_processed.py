"""Build data/processed JSON assets for frontend dataviz."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from gaia_export.archive import ArchiveError
from gaia_export.binaries import (
    LABEL as BINARY_PERIODS_LABEL,
)
from gaia_export.binaries import (
    binary_periods_help,
    binary_totals,
    export_binary_periods,
    link_binary_total,
)
from gaia_export.binned import (
    HR_ABSOLUTE_SOURCE,
    fetch_hr_absolute_histogram,
    hr_absolute_source,
    write_hr_diagram_bins,
)
from gaia_export.black_holes import (
    BLACK_HOLES_PATH,
    DR3_BLACK_HOLES_PATH,
    DR3_SOURCE,
    axis_bounds,
    dr3_black_holes,
    fetch_black_holes,
    write_black_holes,
)
from gaia_export.companions import (
    export_planet_candidates,
    export_prerelease_along_scan,
)
from gaia_export.companions.site import (
    PLANET_DISTANCES_PATH,
    PLANET_PERIODS_PATH,
    TRANSIT_SIZES_PATH,
    dr4_exoplanet_entries,
    site_planets,
    write_planet_distances,
    write_planet_periods,
    write_transit_sizes,
)
from gaia_export.euclid import (
    EuclidArchiveError,
    export_euclid_crossmatch,
)
from gaia_export.euclid import (
    manifest_entries as euclid_manifest_entries,
)
from gaia_export.exoplanets import NASA_CREDIT, export_giant_orbits, giant_orbits_count
from gaia_export.galaxies import export_local_galaxies
from gaia_export.galaxy_distances import export_galaxy_distances, galaxy_distance_count
from gaia_export.manifest import (
    build_manifest,
    entries_of_other_releases,
    merge_release_entries,
    read_manifest,
    write_manifest,
)
from gaia_export.release import DR3, DR4, UnmappedExtract, get_release
from gaia_export.stars import (
    export_disk_stars_sample,
    export_milky_way_disk,
    fetch_disk_stars_table,
    fetch_milky_way_disk_table,
)
from gaia_export.summary import export_summary, export_summary_live
from gaia_export.validate import check_file_size

# Datasets that do not come from a Gaia catalogue alone, so they carry no release.
NON_GAIA_DATASETS = frozenset({"giant_orbits", "euclid_overlap", "euclid_recovery"})


def _columnar_count(path: Path) -> int:
    if not path.is_file():
        return 0
    payload = json.loads(path.read_text(encoding="utf-8"))
    return int(payload["count"])


def _export_dr4(
    processed_dir: Path, *, fetch_companions: bool, fetch_gaia: bool
) -> int:
    """Write the DR4 files asked for and add their site entries to the manifest."""
    if not fetch_companions and not fetch_gaia:
        print(
            "Pass --fetch-gaia for the DR4 catalogue charts, "
            "--fetch-companions for the DR4 exoplanet view."
        )
        return 0
    code = 0
    if fetch_gaia:
        code |= _export_dr4_catalogue(processed_dir)
    if fetch_companions:
        code |= _export_dr4_companions(processed_dir)
    return code


def _approx_millions(value: int) -> str:
    rounded = round(value / 1_000_000)
    word = "presque" if rounded * 1_000_000 > value else "plus de"
    return f"{word} {rounded} millions"


def _format_count(value: int) -> str:
    """French thousands separator, as in the DR3 help texts."""
    return f"{value:,}".replace(",", "\u202f")


def _dr4_entry(
    processed_dir: Path, dataset_id: str, path: str, **overrides: Any
) -> dict[str, Any]:
    """Copy the DR3 entry of the same chart, pointed at the DR4 file.

    Labels and help texts stay those of DR3, so the switch keeps the same story.
    Texts quoting a DR3 number are replaced through ``overrides``.
    """
    manifest = read_manifest(processed_dir / "manifest.json") or {"datasets": []}
    for dataset in manifest["datasets"]:
        if dataset.get("id") == dataset_id and dataset.get("release") == DR3.id:
            return {**dataset, "path": path, "release": DR4.id, **overrides}
    msg = f"No DR3 entry for {dataset_id}: run the DR3 export first"
    raise RuntimeError(msg)


def _dr4_step(processed_dir: Path, name: str, step) -> int:
    """Run one DR4 extract and merge its manifest entries at once.

    A failed extract is reported and skipped; the others still run.
    """
    try:
        entries = step()
    except (ArchiveError, UnmappedExtract, ValueError, RuntimeError) as exc:
        print(f"DR4 {name} not written: {exc}", file=sys.stderr)
        return 1
    ids = [entry["id"] for entry in entries]
    merge_release_entries(processed_dir / "manifest.json", DR4.id, entries, owned=ids)
    print(f"DR4 {name}: merged {', '.join(ids)}")
    return 0


def black_hole_entry(records: list[dict[str, Any]]) -> dict[str, Any]:
    confirmed = sum(r["status"] == "confirmed" for r in records)
    candidates = len(records) - confirmed
    weighed = sum(
        r["status"] == "candidate" and r["mass_msun"] is not None for r in records
    )
    return {
        "id": "black_holes",
        "release": DR4.id,
        "path": BLACK_HOLES_PATH,
        "tier": "C",
        "format": "columnar",
        "label": "Des trous noirs",
        "helpText": (
            "Quand une étoile très massive meurt, elle peut s’effondrer en trou noir : "
            "un astre si dense que même la lumière n’en sort pas. Seul, il est invisible. "
            "Mais s’il a une étoile compagne, Gaia la voit tourner autour de… rien. "
            "Avec DR4, la famille de Gaia compte désormais "
            f"{confirmed} trous noirs confirmés, plus {candidates} candidats, dont "
            f"{weighed} ont une masse estimée et figurent sur le graphique."
        ),
        "count": confirmed,
        "sourceNote": "gaiadr4.bh_two_body_orbit, masse du compagnon sombre et parallaxe",
    }


def dr3_black_hole_entry() -> dict[str, Any]:
    return {
        "id": "black_holes",
        "release": DR3.id,
        "path": DR3_BLACK_HOLES_PATH,
        "tier": "C",
        "format": "columnar",
        "label": "Des trous noirs",
        "helpText": (
            "Quand une étoile très massive meurt, elle peut s’effondrer en trou noir : "
            "un astre si dense que même la lumière n’en sort pas. Seul, il est invisible. "
            "Mais s’il a une étoile compagne, Gaia la voit tourner autour de… rien. "
            "Gaia DR3 ne publiait pas de catalogue de trous noirs. Mais 2 d’entre eux, "
            "Gaia BH1 et BH2, ont été trouvés dans ses données par la suite. Ils sont "
            "placés ici avec la masse et la distance publiées à leur découverte, en 2023."
        ),
        "count": 2,
        "sourceNote": "Gaia BH1 et BH2, El-Badry et al. 2023 (MNRAS)",
    }


def _export_dr4_catalogue(processed_dir: Path) -> int:
    """DR4 versions of the catalogue charts, under ``data/processed/dr4/``."""
    dr4_dir = processed_dir / DR4.id

    def summary() -> list[dict[str, Any]]:
        counts = export_summary_live(dr4_dir / "summary", DR4)
        total = _approx_millions(counts["galaxy_candidates_total"])
        return [
            _dr4_entry(
                processed_dir, "catalog_totals", "dr4/summary/catalog_totals.json"
            ),
            _dr4_entry(
                processed_dir,
                "galaxy_funnel",
                "dr4/summary/galaxy_funnel.json",
                helpText=(
                    f"Pour une partie des {total} galaxies probables que Gaia a "
                    "recensées, Gaia peut estimer à quelle distance elles se "
                    "trouvent. Pour certaines, elle peut mesurer aussi leur forme."
                ),
            ),
        ]

    def milky_way() -> list[dict[str, Any]]:
        table = fetch_milky_way_disk_table(DR4)
        info = export_milky_way_disk(dr4_dir / "points", table, DR4)
        return [
            _dr4_entry(
                processed_dir,
                "milky_way_space3d",
                "dr4/points/milky_way_space3d.json",
                count=info["count"],
            )
        ]

    def hr_diagram() -> list[dict[str, Any]]:
        binned = dr4_dir / "binned"
        partial = binned / "hr_diagram_bins.partial.json"
        counts = fetch_hr_absolute_histogram(partial, DR4)
        write_hr_diagram_bins(
            binned / "hr_diagram_bins.json",
            counts=counts,
            source=hr_absolute_source(DR4),
            release=DR4,
        )
        partial.unlink(missing_ok=True)
        return [
            _dr4_entry(
                processed_dir,
                "hr_diagram_bins",
                "dr4/binned/hr_diagram_bins.json",
                sourceNote=(
                    "gaiadr4 absolute G magnitude for sources with a reliable parallax"
                ),
            )
        ]

    def galaxy_distances() -> list[dict[str, Any]]:
        count = export_galaxy_distances(
            dr4_dir / "binned" / "galaxy_distances.json", DR4
        )
        return [
            _dr4_entry(
                processed_dir,
                "galaxy_distances",
                "dr4/binned/galaxy_distances.json",
                count=count,
                helpText=(
                    f"Pour les {_format_count(count)} galaxies dont la distance est "
                    "estimée. Plus la barre est à droite, plus leur lumière a été "
                    "étirée vers le rouge par son long voyage jusqu’à nous."
                ),
            )
        ]

    def binary_periods() -> list[dict[str, Any]]:
        count = export_binary_periods(dr4_dir / "binned" / "binary_periods.json", DR4)
        binaries = link_binary_total(dr4_dir) or 0
        return [
            _dr4_entry(
                processed_dir,
                "binary_periods",
                "dr4/binned/binary_periods.json",
                count=count,
                helpText=binary_periods_help(count, binaries),
                sourceNote="gaiadr4.nss_two_body_orbit, période orbitale",
            )
        ]

    def black_holes() -> list[dict[str, Any]]:
        records = fetch_black_holes(DR4)
        axis = axis_bounds(records)
        write_black_holes(processed_dir / BLACK_HOLES_PATH, records, axis=axis)
        write_black_holes(
            processed_dir / DR3_BLACK_HOLES_PATH,
            dr3_black_holes(),
            axis=axis,
            release=DR3,
            label_all=True,
            source=DR3_SOURCE,
        )
        merge_release_entries(
            processed_dir / "manifest.json",
            DR3.id,
            [dr3_black_hole_entry()],
            owned=["black_holes"],
        )
        return [black_hole_entry(records)]

    steps = [
        ("summary", summary),
        ("black holes", black_holes),
        ("galaxy distances", galaxy_distances),
        ("binary periods", binary_periods),
        ("Milky Way sample", milky_way),
        # Last: about twenty archive jobs over the whole catalogue.
        ("HR diagram", hr_diagram),
    ]
    code = 0
    for name, step in steps:
        code |= _dr4_step(processed_dir, name, step)
    link_binary_total(dr4_dir)
    for path in dr4_dir.rglob("*.json"):
        check_file_size(path)
    return code


def _export_dr4_companions(processed_dir: Path) -> int:
    """Write DR4 companion files and add their site entries to the manifest."""
    companions_dir = processed_dir / "companions"
    cache_dir = processed_dir.parent / "cache"
    along_path = companions_dir / "prerelease_along_scan.json"
    along_count = export_prerelease_along_scan(along_path, cache_dir=cache_dir)
    print(f"Prerelease along-scan rows: {along_count:,}")

    planets_path = companions_dir / "planet_candidates.json"
    try:
        records = export_planet_candidates(planets_path, release=DR4)
    except (ArchiveError, UnmappedExtract) as exc:
        print(
            "DR4 companion tables were not read from the archive. "
            f"The prerelease series is on disk. Archive error: {exc}",
            file=sys.stderr,
        )
        return 1
    print(f"Planet candidates: {len(records):,}")
    return _write_dr4_exoplanet_view(processed_dir, records)


def _write_dr4_exoplanet_view(
    processed_dir: Path, records: list[dict[str, Any]]
) -> int:
    """Write the three DR4 exoplanet charts and merge their manifest entries."""
    planets = site_planets(records)
    distances = write_planet_distances(processed_dir / PLANET_DISTANCES_PATH, planets)
    periods = write_planet_periods(processed_dir / PLANET_PERIODS_PATH, planets)
    sizes = write_transit_sizes(processed_dir / TRANSIT_SIZES_PATH, planets)
    print(
        f"DR4 exoplanet view: {distances:,} distances, {periods:,} periods, "
        f"{sizes:,} transit sizes"
    )
    entries = dr4_exoplanet_entries(distances=distances, periods=periods, sizes=sizes)
    merge_release_entries(
        processed_dir / "manifest.json",
        DR4.id,
        entries,
        owned=("planet_distances", "planet_periods", "transit_sizes"),
    )
    print(f"Merged {len(entries)} DR4 entries into {processed_dir / 'manifest.json'}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--release",
        choices=["dr3", "dr4"],
        default="dr3",
        help="Archive schema. dr4 writes its files under data/processed/dr4/",
    )
    parser.add_argument(
        "--fetch-gaia",
        action="store_true",
        help="Refresh summary counts, disk samples, the absolute-magnitude diagram, galaxy distances, and binary periods from Gaia Archive",
    )
    parser.add_argument(
        "--fetch-exoplanets",
        action="store_true",
        help="Refresh confirmed giant-planet orbits from the NASA Exoplanet Archive",
    )
    parser.add_argument(
        "--fetch-euclid",
        action="store_true",
        help="Refresh the Euclid DR1 × Gaia DR3 comparison from the NASA IRSA mirror",
    )
    parser.add_argument(
        "--fetch-companions",
        action="store_true",
        help="Refresh DR4 planet candidates and the pre-release along-scan series",
    )
    parser.add_argument(
        "--processed-dir",
        type=Path,
        default=ROOT / "data" / "processed",
    )
    parser.add_argument(
        "--galaxies-csv",
        type=Path,
        default=ROOT / "data" / "local_galaxies_dr3.csv",
    )
    args = parser.parse_args(argv)
    release = get_release(args.release)
    if release.id == "dr4":
        if args.fetch_exoplanets or args.fetch_euclid:
            print(
                "Ignoring --fetch-exoplanets and --fetch-euclid on DR4. "
                "They read other archives, not Gaia DR4."
            )
        return _export_dr4(
            args.processed_dir,
            fetch_companions=args.fetch_companions,
            fetch_gaia=args.fetch_gaia,
        )
    if args.fetch_companions:
        print(
            "Companion extracts are defined for Gaia DR4. Pass --release dr4.",
            file=sys.stderr,
        )
        return 2

    processed_dir = args.processed_dir
    binned_dir = processed_dir / "binned"
    points_dir = processed_dir / "points"

    export_summary(processed_dir, fetch_gaia=args.fetch_gaia)

    galaxy_stats = export_local_galaxies(args.galaxies_csv, points_dir)

    stars_count = 0
    hr_path = binned_dir / "hr_diagram_bins.json"
    hr_partial = binned_dir / "hr_diagram_bins.partial.json"
    hr_source = "gaiadr3 absolute G magnitude for sources with a reliable parallax"

    milky_space_count = _columnar_count(points_dir / "milky_way_space3d.json")
    orbits_path = processed_dir / "exoplanets" / "giant_orbits.json"

    if args.fetch_gaia:
        table = fetch_disk_stars_table()
        star_info = export_disk_stars_sample(points_dir, table)
        stars_count = star_info["count"]
        milky_info = export_milky_way_disk(points_dir, fetch_milky_way_disk_table())
        milky_space_count = milky_info["count"]
        counts = fetch_hr_absolute_histogram(hr_partial)
        write_hr_diagram_bins(hr_path, counts=counts, source=HR_ABSOLUTE_SOURCE)
        hr_partial.unlink(missing_ok=True)
        export_galaxy_distances(binned_dir / "galaxy_distances.json")
        export_binary_periods(binned_dir / "binary_periods.json")

    if args.fetch_exoplanets:
        orbit_count = export_giant_orbits(orbits_path)
        print(f"Giant exoplanet orbits: {orbit_count:,}")

    euclid_path = processed_dir / "summary" / "euclid_crossmatch.json"
    if args.fetch_euclid:
        try:
            export_euclid_crossmatch(
                euclid_path, cache_dir=processed_dir.parent / "cache" / "euclid"
            )
        except EuclidArchiveError as exc:
            print(
                f"Euclid comparison not refreshed, the file on disk is kept: {exc}",
                file=sys.stderr,
            )

    link_binary_total(processed_dir)
    for path in processed_dir.rglob("*.json"):
        if path.name == "manifest.json":
            continue
        check_file_size(path)

    datasets = [
        {
            "id": "catalog_totals",
            "path": "summary/catalog_totals.json",
            "tier": "A",
            "format": "summary",
            "label": "Surtout des étoiles",
            "helpText": "Presque tout ce que Gaia a recensé, ce sont des étoiles. Le reste n’en représente qu’une infime fraction.",
        },
        {
            "id": "galaxy_funnel",
            "path": "summary/galaxy_funnel.json",
            "tier": "A",
            "format": "summary",
            "label": "Que sait Gaia de ces millions de galaxies ?",
            "helpText": "Pour une partie des presque 5 millions de galaxies probables que Gaia a recensées, Gaia peut estimer à quelle distance elles se trouvent. Pour certaines, elle peut mesurer aussi leur forme.",
        },
    ]

    distance_count = galaxy_distance_count(binned_dir / "galaxy_distances.json")
    if distance_count:
        datasets.append(
            {
                "id": "galaxy_distances",
                "path": "binned/galaxy_distances.json",
                "tier": "B",
                "format": "binned1d",
                "label": "À quelle distance sont-elles ?",
                "helpText": (
                    "Pour les 1\u202f367\u202f153 galaxies dont la distance est estimée. "
                    "Plus la barre est à droite, plus leur lumière a été étirée vers le rouge par son long voyage jusqu’à nous."
                ),
                "count": distance_count,
                "sourceNote": "redshift_ugc, distance parcourue par la lumière (Planck 2018)",
            }
        )

    datasets.extend(
        [
            {
                "id": "hr_diagram_bins",
                "path": "binned/hr_diagram_bins.json",
                "tier": "B",
                "format": "binned2d",
                "label": "Trois familles d'étoiles",
                "helpText": "En observant autant d'astres, voit-on des familles se dégager ? Oui ! La plupart des objets repérés par Gaia sont des étoiles. Pour chacune, quand c'est possible, elle mesure une luminosité et une couleur. En les plaçant sur un diagramme, trois groupes nets apparaissent : trois grandes familles, qui correspondent à trois stades de la vie des étoiles.",
                "sourceNote": hr_source,
            },
        ]
    )

    binary_count, binary_total = binary_totals(binned_dir / "binary_periods.json")
    if binary_count:
        datasets.append(
            {
                "id": "binary_periods",
                "path": "binned/binary_periods.json",
                "tier": "B",
                "format": "binned1d",
                "label": BINARY_PERIODS_LABEL,
                "helpText": binary_periods_help(binary_count, binary_total),
                "count": binary_count,
                "sourceNote": "gaiadr3.nss_two_body_orbit, période orbitale",
            }
        )

    orbit_count = giant_orbits_count(orbits_path)
    if orbit_count:
        datasets.append(
            {
                "id": "giant_orbits",
                "path": "exoplanets/giant_orbits.json",
                "tier": "C",
                "format": "columnar",
                "label": "À quelle distance de leur étoile ?",
                "helpText": (
                    "Les planètes géantes déjà confirmées par l’ensemble des télescopes, d’après le catalogue de la NASA. "
                    "On peut les comparer aux candidates de Gaia, sur le même axe. "
                    "Pourquoi pas de version DR3 ? Gaia DR3 ne reposait que sur 34 mois d’observations : "
                    "trop peu pour voir une planète lointaine faire un tour complet autour de son étoile. "
                    "Elle n’avait publié que près de 300 candidates."
                ),
                "count": orbit_count,
                "credit": NASA_CREDIT,
                "sourceNote": "NASA Exoplanet Archive, confirmed planets (pscomppars)",
                "tooltipFields": ["pl_name", "hostname", "pl_orbsmax", "pl_orbper"],
            }
        )

    datasets.extend(euclid_manifest_entries(euclid_path))

    if (processed_dir / DR3_BLACK_HOLES_PATH).is_file():
        datasets.append(dr3_black_hole_entry())

    if milky_space_count:
        datasets.append(
            {
                "id": "milky_way_space3d",
                "path": "points/milky_way_space3d.json",
                "tier": "C",
                "format": "columnar",
                "label": "Notre Galaxie",
                "count": milky_space_count,
                "tooltipFields": [
                    "source_id",
                    "x_gc",
                    "y_gc",
                    "z_gc",
                    "distance_pc",
                    "phot_g_mean_mag",
                ],
                "helpText": "En observant autant d'astres, voit-on une forme émerger ?\n\nSi l'on prend uniquement les objets dont Gaia mesure bien la distance, presque tous à moins de 12\u00a0000 années-lumière, on voit la forme de la Voie lactée, notre galaxie, émerger.",
            }
        )

    if stars_count:
        datasets.append(
            {
                "id": "disk_stars_sample",
                "path": "points/disk_stars_sample.json",
                "tier": "C",
                "format": "columnar",
                "label": "Échantillon d'étoiles du disque",
                "count": stars_count,
                "tooltipFields": ["source_id", "bp_rp", "phot_g_mean_mag", "parallax"],
                "helpText": "Sous-ensemble d'étoiles avec distance fiable, pour nuages de points.",
            }
        )

    for dataset in datasets:
        if dataset["id"] not in NON_GAIA_DATASETS:
            dataset["release"] = DR3.id

    # Keep entries another release's export wrote, such as the DR4 exoplanet view.
    datasets.extend(entries_of_other_releases(processed_dir / "manifest.json", DR3.id))
    manifest = build_manifest(datasets=datasets)
    write_manifest(processed_dir / "manifest.json", manifest)

    print(f"Wrote {processed_dir / 'manifest.json'}")
    print(
        f"Galaxies sky2d: {galaxy_stats['sky2d_count']:,}, space3d: {galaxy_stats['space3d_count']:,}"
    )
    if milky_space_count:
        print(f"Milky Way disk sample: {milky_space_count:,}")
    if stars_count:
        print(f"Disk stars sample: {stars_count:,}")
    else:
        print("Disk stars sample: skipped (use --fetch-gaia)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
