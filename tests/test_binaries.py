"""Period histogram for published Gaia DR3 binary orbits."""

import json

import pytest

from gaia_export.binaries import (
    binary_period_count,
    binary_period_query,
    binary_source_count_query,
    histogram_from_rows,
    write_binary_periods,
)
from gaia_export.release import DR4


def test_period_query_uses_dr3() -> None:
    query = binary_period_query()
    assert "gaiadr3.nss_two_body_orbit" in query
    assert "LOG10(period)" in query
    assert "period > 0" in query
    assert "gaiadr4." not in query


def test_source_count_keeps_only_published_orbits() -> None:
    query = binary_source_count_query()
    assert "COUNT(DISTINCT source_id)" in query
    assert "EclipsingBinary" in query
    assert "AstroSpectroSB1" in query
    assert "OrbitalAlternative" not in query
    assert "OrbitalTargetedSearch" not in query


def test_dr4_uses_the_renamed_type_column() -> None:
    query = binary_period_query(DR4)
    assert "gaiadr4.nss_two_body_orbit" in query
    assert "solution_type AS solution_type" in query
    assert "nss_solution_type" not in query
    count = binary_source_count_query(DR4)
    assert "AND solution_type IN" in count
    assert "SB1ScanAngleK1" in count
    assert "Pulsation" not in count


def test_dr4_types_sort_into_series_and_skips() -> None:
    histogram = histogram_from_rows(
        [
            ("SB1ScanAngleK12", 10, 2),
            ("EclipsingSpectroSB1", 5, 3),
            ("OrbitalPoorlyConstrained", 30, 4),
            ("Pulsation", 0, 5),
            ("VIMO", 25, 6),
        ]
    )
    counts = {item["id"]: sum(item["counts"]) for item in histogram["series"]}
    assert counts == {"eclipse": 0, "spectrum": 2, "position": 0, "both": 3}
    assert histogram["skipped_alternative"] == 4
    assert histogram["skipped_not_orbit"] == 11


def test_histogram_sorts_solution_types_into_series() -> None:
    histogram = histogram_from_rows(
        [
            ("EclipsingBinary", -7, 10),
            ("SB1", 10, 4),
            ("SB1C", 10, 1),
            ("SB2", 10, 1),
            ("SB2C", 10, 1),
            ("Orbital", 30, 7),
            ("AstroSpectroSB1", 20, 3),
            ("EclipsingSpectro", 5, 2),
            (" OrbitalAlternative ", 15, 9),
            ("OrbitalTargetedSearchValidated", 12, 1),
        ]
    )

    assert histogram["skipped_alternative"] == 10
    assert histogram["solutions"] == 29
    assert [item["id"] for item in histogram["series"]] == [
        "eclipse",
        "spectrum",
        "position",
        "both",
    ]
    edges = histogram["period"]["edges"]
    assert len(edges) == 30 - (-7) + 2
    assert edges[0] == pytest.approx(10 ** (-7 / 10))
    assert edges[-1] == pytest.approx(10 ** (31 / 10))

    by_id = {item["id"]: item["counts"] for item in histogram["series"]}
    assert by_id["eclipse"][0] == 10
    assert by_id["spectrum"][10 - (-7)] == 7
    assert by_id["both"][5 - (-7)] == 2
    assert by_id["both"][20 - (-7)] == 3
    assert by_id["position"][-1] == 7
    assert all(len(counts) == len(edges) - 1 for counts in by_id.values())


def test_a_star_with_two_methods_counts_once_in_both() -> None:
    rows = [("Orbital", 30, 5), ("SB1", 28, 4), ("EclipsingBinary", 0, 2)]
    repeats = [(1, "Orbital", 30), (1, "SB1", 28), (2, "SB1", 28), (2, "SB1C", 28)]
    histogram = histogram_from_rows(rows, repeats)

    counts = {item["id"]: sum(item["counts"]) for item in histogram["series"]}
    assert counts == {"eclipse": 2, "spectrum": 1 + 1, "position": 4, "both": 1}
    assert histogram["solutions"] == 11 - 2
    assert histogram["merged_repeats"] == 2
    by_id = {item["id"]: item["counts"] for item in histogram["series"]}
    assert by_id["both"][30] == 1


def test_repeats_missing_from_the_histogram_are_refused() -> None:
    with pytest.raises(ValueError, match="do not match"):
        histogram_from_rows([("SB1", 10, 1)], [(1, "SB1", 10), (1, "Orbital", 30)])


def test_repeated_star_query_bins_like_the_histogram() -> None:
    from gaia_export.binaries import repeated_star_query

    query = repeated_star_query(DR4)
    assert "FLOOR(LOG10(o.period) * 10) AS period_bin" in query
    assert "HAVING COUNT(*) > 1" in query
    assert "o.solution_type IN (" in query


def test_unknown_solution_type_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown solution type"):
        histogram_from_rows([("Weird", 0, 1)])


def test_excluded_only_rows_are_refused() -> None:
    with pytest.raises(ValueError, match="no binary orbits"):
        histogram_from_rows([("OrbitalAlternative", 0, 3)])


def test_write_records_distinct_stars(tmp_path) -> None:
    histogram = histogram_from_rows([("Orbital", 20, 4), ("SB1", 8, 6)])
    path = tmp_path / "binary_periods.json"
    total = write_binary_periods(path, histogram, sources=9, source="test")
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert total == 10
    assert payload["solutions"] == 10
    assert payload["sources"] == 9
    assert binary_period_count(path) == 10


def test_link_binary_total_copies_the_catalogue_count(tmp_path) -> None:
    from gaia_export.binaries import link_binary_total

    (tmp_path / "summary").mkdir()
    (tmp_path / "binned").mkdir()
    (tmp_path / "summary" / "catalog_totals.json").write_text(
        json.dumps({"rows": [{"id": "binary_stars", "count": 42}]})
    )
    (tmp_path / "binned" / "binary_periods.json").write_text(
        json.dumps({"solutions": 7})
    )
    assert link_binary_total(tmp_path) == 42
    payload = json.loads((tmp_path / "binned" / "binary_periods.json").read_text())
    assert payload == {"solutions": 7, "binaries": 42}
    assert link_binary_total(tmp_path / "missing") is None
