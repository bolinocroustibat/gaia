"""Shared pieces of the release exports: file layout, steps and manifest merges.

Every catalogue writes under its own folder, ``data/processed/<release>/``, and
sources from outside Gaia under ``data/processed/external/``. A step fetches
or reads one chart and returns its manifest entries; the manifest is updated
after each step, so a failed step leaves the others in place.
"""

import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from gaia_export.archive import ArchiveError
from gaia_export.manifest import merge_release_entries
from gaia_export.release import Release, UnmappedExtract
from gaia_export.validate import check_file_size

Entries = list[dict[str, Any]]
Step = tuple[str, list[str], Callable[[], Entries]]

EXTERNAL = "external"


def catalogue_path(release: Release, *parts: str) -> str:
    return "/".join((release.id, *parts))


def external_path(*parts: str) -> str:
    return "/".join((EXTERNAL, *parts))


def columnar_count(path: Path) -> int:
    if not path.is_file():
        return 0
    return int(json.loads(path.read_text(encoding="utf-8"))["count"])


def run_steps(
    processed_dir: Path,
    release_id: str | None,
    steps: list[Step],
    *,
    refreshed: bool,
) -> int:
    """Run each step and merge the entries it owns. Returns 1 if any step failed."""
    code = 0
    for name, owned, step in steps:
        try:
            entries = step()
        except (
            ArchiveError,
            UnmappedExtract,
            ValueError,
            RuntimeError,
            OSError,
        ) as exc:
            print(f"{name} not written: {exc}", file=sys.stderr)
            code = 1
            continue
        merge_release_entries(
            processed_dir / "manifest.json",
            release_id,
            entries,
            owned=owned,
            refreshed=refreshed,
        )
        ids = ", ".join(entry["id"] for entry in entries) or "nothing"
        print(f"{name}: {ids}")
    return code


def check_sizes(folder: Path) -> None:
    for path in folder.rglob("*.json"):
        check_file_size(path)
