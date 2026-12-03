"""Build data/processed JSON assets for frontend dataviz.

Each Gaia catalogue writes under data/processed/<release>/ and data from
outside Gaia under data/processed/external/. Without a --fetch option nothing
is downloaded: the manifest entries are rebuilt from the files on disk.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from gaia_export.exports.dr1 import export_dr1
from gaia_export.exports.dr2 import export_dr2
from gaia_export.exports.dr3 import export_dr3
from gaia_export.exports.dr4 import export_dr4
from gaia_export.exports.external import export_external
from gaia_export.release import get_release


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--release",
        choices=["dr1", "dr2", "dr3", "dr4"],
        default="dr3",
        help="Gaia catalogue to export, under data/processed/<release>/",
    )
    parser.add_argument(
        "--fetch-gaia",
        action="store_true",
        help="Download the catalogue charts from the Gaia Archive",
    )
    parser.add_argument(
        "--fetch-companions",
        action="store_true",
        help="Download the DR4 planet candidates and the pre-release along-scan series",
    )
    parser.add_argument(
        "--fetch-exoplanets",
        action="store_true",
        help="Download confirmed giant-planet orbits from the NASA Exoplanet Archive",
    )
    parser.add_argument(
        "--fetch-euclid",
        action="store_true",
        help="Download the Euclid DR1 × Gaia DR3 comparison from the NASA IRSA mirror",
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
    if args.fetch_companions and release.id != "dr4":
        print(
            "Companion extracts are defined for Gaia DR4. Pass --release dr4.",
            file=sys.stderr,
        )
        return 2

    processed_dir = args.processed_dir
    if release.id == "dr4":
        code = export_dr4(
            processed_dir,
            fetch_gaia=args.fetch_gaia,
            fetch_companions=args.fetch_companions,
        )
    elif release.id == "dr1":
        code = export_dr1(processed_dir, fetch_gaia=args.fetch_gaia)
    elif release.id == "dr2":
        code = export_dr2(processed_dir, fetch_gaia=args.fetch_gaia)
    else:
        code = export_dr3(
            processed_dir, fetch_gaia=args.fetch_gaia, galaxies_csv=args.galaxies_csv
        )
    code |= export_external(
        processed_dir,
        fetch_exoplanets=args.fetch_exoplanets,
        fetch_euclid=args.fetch_euclid,
    )
    return code


if __name__ == "__main__":
    raise SystemExit(main())
