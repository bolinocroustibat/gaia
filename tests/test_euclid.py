"""Euclid DR1 × Gaia DR3 comparison: matching rules, fields, output."""

import json
import math

import numpy as np
import pytest
from astropy.table import MaskedColumn, Table

from gaia_export import euclid
from gaia_export.euclid import (
    CATEGORIES,
    EuclidArchiveError,
    EuclidNeighbour,
    EuclidObject,
    Field,
    GaiaSource,
    _optional_float,
    _optional_int,
    classify_field,
    euclid_field_query,
    euclid_type,
    ewkb_point,
    fetch_band,
    field_area_deg2,
    find_neighbours,
    gaia_field_query,
    gaia_type,
    in_survey,
    manifest_entries,
    propagate,
    separation_arcsec,
    spread_order,
    summary_payload,
    tile_fields,
    tile_query,
    vis_magnitude,
    write_crossmatch,
)

CENTRE = Field(ra=60.0, dec=-50.0, l=258.0, b=-45.0)
ARCSEC = 1 / 3600


def _gaia(source_id: int, ra: float = 60.0, g: float | None = 18.0, kind: str = "star"):
    return GaiaSource(source_id, ra, -50.0, g, kind)


def _euclid(
    source_id: int,
    object_id: int,
    *,
    offset_arcsec: float = 0.0,
    gaia_id: int | None = None,
    ie: float | None = 18.2,
    kind: str = "star",
):
    ra = 60.0 + offset_arcsec * ARCSEC / math.cos(math.radians(-50.0))
    return EuclidNeighbour(source_id, object_id, ra, -50.0, gaia_id, ie, kind)


def test_phz_flag_keeps_single_classes_only() -> None:
    assert euclid_type(1) == "star"
    assert euclid_type(2) == "galaxy"
    assert euclid_type(4) == "qso"
    assert euclid_type(3) == "other"  # star or galaxy
    assert euclid_type(8) == "other"  # globular cluster
    assert euclid_type(None) == "other"


def test_gaia_type_needs_a_majority() -> None:
    assert gaia_type(0.9, 0.05, 0.05) == "star"
    assert gaia_type(0.1, 0.8, 0.1) == "galaxy"
    assert gaia_type(0.1, 0.1, 0.8) == "qso"
    assert gaia_type(0.4, 0.3, 0.3) == "other"
    assert gaia_type(None, None, None) == "other"


def test_white_dwarfs_and_binaries_count_as_stars() -> None:
    assert gaia_type(0.1, 0.02, 0.03) == "star"


def test_vis_magnitude_is_ab_from_microjansky() -> None:
    assert vis_magnitude(3631e6) == pytest.approx(0.0, abs=1e-3)
    assert vis_magnitude(1.0) == pytest.approx(23.9)
    assert vis_magnitude(0) is None
    assert vis_magnitude(None) is None


def test_source_ids_stay_exact() -> None:
    big = 4_295_806_720_000_000_123
    assert _optional_int(big) == big


def test_propagation_moves_by_proper_motion() -> None:
    ra, dec = propagate(60.0, 0.0, 1000.0, 1000.0, years=3.6)
    assert separation_arcsec(60.0, 0.0, ra, dec) == pytest.approx(
        3.6 * math.sqrt(2), rel=1e-3
    )
    assert propagate(60.0, 0.0, None, None) == (60.0, 0.0)


def test_single_linked_neighbour_is_sure() -> None:
    tally = classify_field(
        CENTRE,
        [_gaia(1)],
        [_euclid(1, 10, offset_arcsec=0.1, gaia_id=1)],
        {"star": 1, "galaxy": 5},
    )
    assert tally.counts["both_sure"]["star"] == 1
    assert sum(tally.counts["both_uncertain"].values()) == 0
    # The matched star is not counted again as Euclid only.
    assert tally.counts["euclid_only"]["star"] == 0
    assert tally.counts["euclid_only"]["galaxy"] == 5


def test_doubts_are_counted_with_their_reason() -> None:
    gaia = [_gaia(1), _gaia(2, ra=60.01), _gaia(3, ra=60.02)]
    shift = ARCSEC / math.cos(math.radians(-50.0))
    neighbours = [
        # 1: two Euclid objects inside 1″, the pipeline linked one.
        EuclidNeighbour(1, 10, 60.0 + 0.1 * shift, -50.0, 1, 18.2, "star"),
        EuclidNeighbour(1, 11, 60.0 + 0.7 * shift, -50.0, None, 21.0, "galaxy"),
        # 2: close by position, but the pipeline did not link it.
        EuclidNeighbour(2, 20, 60.01 + 0.5 * shift, -50.0, None, 18.1, "star"),
        # 3: linked, but far brighter in Euclid than in Gaia.
        EuclidNeighbour(3, 30, 60.02, -50.0, 3, 15.0, "star"),
    ]
    tally = classify_field(CENTRE, gaia, neighbours, {"star": 3, "galaxy": 1})
    assert tally.counts["both_uncertain"]["star"] == 3
    assert tally.gaia_counts["both_uncertain"]["star"] == 3
    assert tally.reasons == {
        "crowded": 1,
        "no_pipeline_link": 1,
        "magnitude_gap": 1,
    }
    # The galaxy beside star 1 is not its match: Gaia does not see it.
    assert tally.counts["euclid_only"] == {"galaxy": 1}
    euclid_total = sum(
        sum(tally.counts[category].values())
        for category in ("both_sure", "both_uncertain", "euclid_only")
    )
    assert euclid_total == 4


def test_a_shared_euclid_match_counts_once() -> None:
    gaia = [_gaia(1), _gaia(2, ra=60.0 + 0.3 * ARCSEC / math.cos(math.radians(-50.0)))]
    neighbours = [
        EuclidNeighbour(1, 10, 60.0, -50.0, None, 18.0, "star"),
        EuclidNeighbour(2, 10, 60.0, -50.0, None, 18.0, "star"),
    ]
    tally = classify_field(CENTRE, gaia, neighbours, {"star": 1})
    both = sum(tally.counts["both_uncertain"].values()) + sum(
        tally.counts["both_sure"].values()
    )
    assert both == 1
    assert sum(tally.gaia_counts["both_uncertain"].values()) == 2


def test_gaia_source_without_neighbour_is_gaia_only() -> None:
    tally = classify_field(
        CENTRE,
        [_gaia(1, g=9.0)],
        [_euclid(1, 10, offset_arcsec=1.5)],  # beyond 1″
        {},
    )
    assert tally.counts["gaia_only"]["star"] == 1


def test_missing_magnitude_does_not_create_a_doubt() -> None:
    tally = classify_field(
        CENTRE, [_gaia(1, g=None)], [_euclid(1, 10, gaia_id=1, ie=None)], {"star": 1}
    )
    assert tally.counts["both_sure"]["star"] == 1


def test_masked_archive_values_read_as_missing() -> None:
    row = Table({"g": MaskedColumn([18.0, 0.0], mask=[False, True])})[1]
    assert _optional_float(row["g"]) is None
    assert _optional_float(np.ma.masked) is None
    assert _optional_int(row["g"]) is None


def test_neighbours_are_found_locally() -> None:
    shift = ARCSEC / math.cos(math.radians(-50.0))
    euclid_objects = [
        EuclidObject(10, 60.0 + 0.2 * shift, -50.0, 1, 18.2, "star"),
        EuclidObject(11, 60.0, -50.0 + 0.8 * ARCSEC, None, 22.0, "galaxy"),
        EuclidObject(12, 60.0 + 1.5 * shift, -50.0, None, 21.0, "galaxy"),
        EuclidObject(13, 60.0, -50.0 + 3 * ARCSEC, None, 21.0, "galaxy"),
    ]
    found = find_neighbours([_gaia(1)], euclid_objects)
    assert sorted(n.object_id for n in found) == [10, 11]
    assert all(n.source_id == 1 for n in found)


def test_ewkb_point_reads_irsa_positions() -> None:
    # A real ``pt`` value from euclid.plane_euclid_dr1.
    ra, dec = ewkb_point("0101000020E6100000A852B3075A8258409B3A8F8AFFBF4AC0")
    assert ra == pytest.approx(98.036745)
    assert dec == pytest.approx(-53.499986)


def test_tile_fields_skip_the_plane_and_repeats() -> None:
    rows = [
        ("102019591", 60.0, -50.0),  # VIS
        ("102019591", 60.0, -50.0),  # NISP, same tile
        ("102000001", 266.4, -28.9),  # Galactic centre
    ]
    fields = tile_fields(rows)
    assert len(fields) == 1
    assert abs(fields[0].b) >= 15.0


def test_spread_order_starts_with_the_ends() -> None:
    covered = [Field(ra=float(ra), dec=-50.0, l=0.0, b=-50.0) for ra in range(0, 50, 5)]
    order = [f.ra for f in spread_order(covered)]
    assert sorted(order) == [float(ra) for ra in range(0, 50, 5)]
    assert order[:2] == [0.0, 45.0]


def test_band_skips_tiles_outside_the_survey(tmp_path, monkeypatch) -> None:
    fields = [Field(ra=float(ra), dec=-50.0, l=0.0, b=-50.0) for ra in range(0, 50, 5)]

    def fake_fetch(centre, cache_dir):
        n = 0 if centre.ra in (0.0, 45.0) else 500
        return {
            "gaia": [],
            "euclid_counts": {"galaxy": n},
            "euclid_untyped": 0,
            "neighbours": [],
        }

    monkeypatch.setattr(euclid, "fetch_field", fake_fetch)
    kept = fetch_band(fields, tmp_path, per_band=3)
    assert len(kept) == 3
    assert all(centre.ra not in (0.0, 45.0) for centre, _ in kept)


def test_fields_without_phz_types_are_set_aside() -> None:
    typed = {"euclid_counts": {"galaxy": 900, "other": 100}, "euclid_untyped": 20}
    untyped = {"euclid_counts": {"other": 2000}, "euclid_untyped": 2000}
    assert in_survey(typed)
    assert not in_survey(untyped)
    assert not in_survey({"euclid_counts": {"galaxy": 50}, "euclid_untyped": 0})


def test_band_skips_a_field_irsa_drops(tmp_path, monkeypatch) -> None:
    fields = [Field(ra=float(ra), dec=-50.0, l=0.0, b=-50.0) for ra in range(0, 50, 5)]

    def flaky_fetch(centre, cache_dir):
        if centre.ra == 0.0:
            raise EuclidArchiveError("job hung")
        return {
            "gaia": [],
            "euclid_counts": {"galaxy": 500},
            "euclid_untyped": 0,
            "neighbours": [],
        }

    monkeypatch.setattr(euclid, "fetch_field", flaky_fetch)
    kept = fetch_band(fields, tmp_path, per_band=3)
    assert len(kept) == 3
    assert all(centre.ra != 0.0 for centre, _ in kept)


def test_queries_avoid_uploads() -> None:
    # IRSA stalls for hours on uploaded tables: every query is a plain one.
    queries = [tile_query(), gaia_field_query(CENTRE), euclid_field_query(CENTRE)]
    assert not any("TAP_UPLOAD" in query for query in queries)
    assert "gaia_dr3_source" in queries[1]
    assert "euclid_dr1_phz_classification_wide" in queries[2]
    assert "spurious_flag" in queries[2]


def test_summary_round_trip(tmp_path) -> None:
    tally = classify_field(
        CENTRE,
        [_gaia(1), _gaia(2, ra=60.05, g=8.0)],
        [_euclid(1, 10, gaia_id=1)],
        {"star": 1, "galaxy": 100},
    )
    payload = summary_payload([CENTRE], tally)
    assert payload["categories"] == list(CATEGORIES)
    assert payload["area_deg2"] == pytest.approx(field_area_deg2([CENTRE]), abs=1e-3)
    path = tmp_path / "summary" / "euclid_crossmatch.json"
    assert write_crossmatch(path, payload) == 102
    stored = json.loads(path.read_text(encoding="utf-8"))
    star = next(row for row in stored["rows"] if row["id"] == "star")
    assert star["counts"] == {
        "gaia_only": 1,
        "both_sure": 1,
        "both_uncertain": 0,
        "euclid_only": 0,
    }
    entries = manifest_entries(path, "external/euclid/crossmatch.json")
    assert [entry["id"] for entry in entries] == ["euclid_overlap", "euclid_recovery"]
    assert entries[0]["path"] == "external/euclid/crossmatch.json"
    assert stored["gaia_rows"][0]["counts"] == {
        "both_sure": 1,
        "both_uncertain": 0,
        "gaia_only": 1,
    }
    assert all("release" not in entry for entry in entries)


def test_no_manifest_entry_without_data(tmp_path) -> None:
    assert manifest_entries(tmp_path / "missing.json", "external/euclid/x.json") == []
