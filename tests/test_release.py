"""Release schemas and the DR3 queries that go through them."""

import pytest

from gaia_export.binaries import binary_period_query, binary_source_count_query
from gaia_export.binned import hr_chunk_query
from gaia_export.galaxy_distances import galaxy_distance_query
from gaia_export.quasars import pure_subsample_select
from gaia_export.release import DR3, DR4, UnmappedExtract, get_release
from gaia_export.stars import disk_stars_query, milky_way_disk_query
from gaia_export.summary import (
    catalog_total_query,
    galaxy_funnel_queries,
    object_type_counts_query,
)


def test_table_qualifies_the_schema() -> None:
    assert DR3.table("gaia_source") == "gaiadr3.gaia_source"
    assert DR4.table("nss_masses") == "gaiadr4.nss_masses"


def test_table_rejects_a_qualified_name() -> None:
    with pytest.raises(ValueError):
        DR3.table("gaiadr3.gaia_source")


def test_dr3_queries_use_the_dr3_schema() -> None:
    queries = [
        disk_stars_query(),
        milky_way_disk_query(),
        hr_chunk_query(0, 10),
        galaxy_distance_query(),
        binary_period_query(),
        binary_source_count_query(),
        pure_subsample_select(),
        pure_subsample_select(join_gaia_source=True),
        catalog_total_query(),
        object_type_counts_query(),
    ]
    for query in queries:
        assert "gaiadr3." in query
        assert "gaiadr4." not in query


def test_dr4_queries_use_the_dr4_schema() -> None:
    queries = [
        milky_way_disk_query(DR4),
        hr_chunk_query(0, 10, DR4),
        galaxy_distance_query(DR4),
        binary_period_query(DR4),
        binary_source_count_query(DR4),
        pure_subsample_select(release=DR4),
        catalog_total_query(DR4),
        object_type_counts_query(DR4),
    ]
    for query in queries:
        assert "gaiadr4." in query
        assert "gaiadr3." not in query


def test_dr4_reads_binarity_from_all_source_flags() -> None:
    query = object_type_counts_query(DR4)
    assert "gaiadr4.all_source_flags" in query
    assert "in_gaia_source = 'true'" in query


def test_dr4_galaxy_funnel_counts_each_step() -> None:
    queries = galaxy_funnel_queries(DR4)
    assert set(queries) == {
        "galaxy_candidates_total",
        "galaxy_candidates_with_redshift",
        "galaxy_candidates_with_shape",
    }
    assert all("gaiadr4.galaxy_candidates" in q for q in queries.values())
    assert "radius_sersic IS NOT NULL" in queries["galaxy_candidates_with_shape"]
    assert "CASE" not in " ".join(queries.values())


def test_dr4_refuses_the_disk_star_sample() -> None:
    with pytest.raises(UnmappedExtract):
        disk_stars_query(DR4)


def test_get_release_names() -> None:
    assert get_release("DR3") is DR3
    assert get_release("dr4") is DR4
    with pytest.raises(ValueError):
        get_release("dr5")


def test_resolved_pairs_alone_are_not_counted_as_binaries() -> None:
    from gaia_export.summary import count_likely_binary_stars, object_type_display_rows

    groups = {None: 5, 0: 100, 1: 10, 4: 3, 8: 40, 9: 2}
    assert count_likely_binary_stars(groups) == 15
    rows = {
        r["object_type"]: r["count"] for r in object_type_display_rows(groups, 7, 3)
    }
    assert rows["binary_stars"] == 15
    assert rows["other_sources"] == 160 - 15 - 7 - 3


def test_dr2_queries_use_the_dr2_schema() -> None:
    from gaia_export.release import DR2
    from gaia_export.summary import dr2_queries

    queries = [milky_way_disk_query(DR2), hr_chunk_query(0, 10, DR2)]
    queries += list(dr2_queries(DR2).values())
    for query in queries:
        assert "gaiadr2." in query
        assert "gaiadr3." not in query and "gaiadr4." not in query
    assert "gaiadr2.aux_allwise_agn_gdr2_cross_id" in dr2_queries(DR2)["qso_both"]
    assert get_release("dr2") is DR2


def test_dr2_refuses_charts_it_has_no_data_for() -> None:
    from gaia_export.release import DR2

    for builder in (
        galaxy_distance_query,
        binary_period_query,
        object_type_counts_query,
        disk_stars_query,
    ):
        with pytest.raises(UnmappedExtract):
            builder(DR2)


def test_env_file_lines(tmp_path) -> None:
    from gaia_export.archive import read_env_file

    path = tmp_path / ".env"
    path.write_text("# comment\nGAIA_USER=someone\n\nGAIA_PASSWORD='a=b!'\nbroken\n")
    assert read_env_file(path) == {"GAIA_USER": "someone", "GAIA_PASSWORD": "a=b!"}
    assert read_env_file(tmp_path / "missing") == {}
