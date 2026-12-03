"""manifest.json builder for frontend dataviz."""

import json
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from gaia_export.constants import CREDIT, GAIA_RELEASE, LICENSE_ID, LICENSE_URL


def build_manifest(
    *, datasets: list[dict[str, Any]], generated_at: str | None = None
) -> dict[str, Any]:
    return {
        "schemaVersion": 2,
        "release": GAIA_RELEASE,
        "generated_at": generated_at or datetime.now(UTC).isoformat(),
        "license": {"id": LICENSE_ID, "url": LICENSE_URL},
        "credit": CREDIT,
        "source_id_type": "string",
        "datasets": datasets,
    }


def read_manifest(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def entries_of_other_releases(path: Path, release_id: str) -> list[dict[str, Any]]:
    """Entries tagged with another release, kept when this release is rewritten.

    Entries without a release (non-Gaia data) belong to the DR3 export.
    """
    manifest = read_manifest(path)
    if manifest is None:
        return []
    return [
        dataset
        for dataset in manifest["datasets"]
        if dataset.get("release") not in (None, release_id)
    ]


def merge_release_entries(
    path: Path,
    release_id: str | None,
    entries: list[dict[str, Any]],
    *,
    owned: Iterable[str] | None = None,
    refreshed: bool = True,
) -> dict[str, Any]:
    """Replace this export's entries for one release and keep every other entry.

    ``owned`` names the dataset ids this export writes, including ids it left out
    because their file is empty. It defaults to the ids in ``entries``. Two DR4
    exports (companions and catalogue charts) thus keep each other's entries.
    The manifest date, shown as the last data update, moves only when
    ``refreshed``: rebuilding entries from files on disk keeps it.
    """
    replaced = set(owned) if owned is not None else set()
    replaced.update(str(entry["id"]) for entry in entries)
    manifest = read_manifest(path) or build_manifest(datasets=[])
    manifest["datasets"] = [
        dataset
        for dataset in manifest["datasets"]
        if not (dataset.get("release") == release_id and dataset.get("id") in replaced)
    ] + entries
    if refreshed:
        manifest["generated_at"] = datetime.now(UTC).isoformat()
    write_manifest(path, manifest)
    return manifest


def write_manifest(path: Path, manifest: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
