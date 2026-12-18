"""Build the CSV files published on data.gouv.fr, under data/datagouv/<release>/.

Archive results are cached under data/cache/<dataset>/<release>/, so a run that
fails part way resumes where it stopped.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from gaia_export.galaxies_3d import export_galaxies_3d
from gaia_export.release import get_release


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=["galaxies-3d"])
    parser.add_argument("--release", choices=["dr3", "dr4"], default="dr3")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "datagouv")
    parser.add_argument("--cache-dir", type=Path, default=ROOT / "data" / "cache")
    args = parser.parse_args(argv)
    release = get_release(args.release)
    export_galaxies_3d(
        args.output_dir / release.id / "galaxies_3d.csv",
        args.cache_dir / "galaxies_3d" / release.id,
        release,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
