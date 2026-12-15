"""Release exports: one folder per catalogue, manifest merged per release."""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "export_data.py"
_SPEC = importlib.util.spec_from_file_location("export_data_under_test", _SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
_MODULE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MODULE)

_PROCESSED = _SCRIPT.parents[1] / "data" / "processed"


@pytest.fixture(autouse=True)
def no_archive(monkeypatch) -> None:
    def refuse(*args, **kwargs):
        raise AssertionError("an offline export must not query the archive")

    from astroquery.gaia import Gaia

    monkeypatch.setattr(Gaia, "launch_job_async", refuse)


def _datasets(folder: Path) -> list[dict]:
    return json.loads((folder / "manifest.json").read_text(encoding="utf-8"))[
        "datasets"
    ]


def test_companion_flag_requires_dr4(tmp_path, capsys) -> None:
    code = _MODULE.main(["--fetch-companions", "--processed-dir", str(tmp_path)])
    assert code == 2
    assert not (tmp_path / "manifest.json").exists()
    assert "Pass --release dr4" in capsys.readouterr().err


def test_dr3_export_writes_its_folder_and_tags_entries(tmp_path) -> None:
    (tmp_path / "external" / "nasa").mkdir(parents=True)
    shutil.copy(
        _PROCESSED / "external" / "nasa" / "giant_orbits.json",
        tmp_path / "external" / "nasa" / "giant_orbits.json",
    )
    code = _MODULE.main(["--processed-dir", str(tmp_path)])
    assert code == 0
    assert (tmp_path / "dr3" / "summary" / "catalog_totals.json").is_file()
    releases = {d["id"]: d.get("release") for d in _datasets(tmp_path)}
    assert releases.pop("giant_orbits") is None
    assert set(releases.values()) == {"dr3"}
    paths = [d["path"] for d in _datasets(tmp_path)]
    assert all(p.startswith(("dr3/", "external/")) for p in paths)


def test_offline_rebuild_matches_the_published_manifest(tmp_path) -> None:
    shutil.copytree(_PROCESSED, tmp_path, dirs_exist_ok=True)
    before = {(d.get("release"), d["id"]) for d in _datasets(tmp_path)}
    assert _MODULE.main(["--processed-dir", str(tmp_path)]) == 0
    assert _MODULE.main(["--release", "dr4", "--processed-dir", str(tmp_path)]) == 0
    after = _datasets(tmp_path)
    assert {(d.get("release"), d["id"]) for d in after} == before
    for dataset in after:
        assert (tmp_path / dataset["path"]).is_file()


def test_a_network_failure_only_fails_its_step(tmp_path, capsys) -> None:
    from urllib.error import URLError

    from gaia_export.exports.common import Entries, Step, run_steps

    def offline() -> Entries:
        raise URLError("down")

    def fine() -> Entries:
        return []

    steps: list[Step] = [("nasa", [], offline), ("next", [], fine)]
    assert run_steps(tmp_path, None, steps, refreshed=False) == 1
    assert "next: nothing" in capsys.readouterr().out
