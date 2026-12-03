"""Kepler propagation and asteroid queries."""

import numpy as np
import pytest

from gaia_export.asteroids import (
    GM_SUN,
    orbital_elements,
    positions_query,
    propagate,
    semi_major_axis,
    to_ecliptic,
    types_query,
)
from gaia_export.release import DR2, DR3, DR4, UnmappedExtract


def _circular(radius: float) -> np.ndarray:
    speed = np.sqrt(GM_SUN / radius)
    return np.array([[radius, 0.0, 0.0, 0.0, speed, 0.0]])


def test_circular_orbit_turns_a_quarter() -> None:
    radius = 2.5
    period = 2 * np.pi * np.sqrt(radius**3 / GM_SUN)
    moved = propagate(_circular(radius), np.array([0.0]), period / 4)
    np.testing.assert_allclose(moved[0], [0.0, radius, 0.0], atol=1e-9)


def test_eccentric_orbit_comes_back_after_one_period() -> None:
    state = np.array([[2.0, 0.3, 0.1, 0.002, 0.011, 0.001]])
    r = np.linalg.norm(state[0, :3])
    energy = np.sum(state[0, 3:] ** 2) / 2 - GM_SUN / r
    a = -GM_SUN / (2 * energy)
    period = 2 * np.pi * np.sqrt(a**3 / GM_SUN)
    moved = propagate(state, np.array([100.0]), 100.0 + period)
    np.testing.assert_allclose(moved[0], state[0, :3], atol=1e-8)


def test_unbound_orbit_is_left_out() -> None:
    state = np.array([[1.0, 0.0, 0.0, 0.0, 0.05, 0.0]])
    assert np.isnan(propagate(state, np.array([0.0]), 10.0)).all()


def test_ecliptic_pole_lands_on_z() -> None:
    obliquity = np.radians(23.439291)
    pole = np.array([[0.0, -np.sin(obliquity), np.cos(obliquity)]])
    np.testing.assert_allclose(to_ecliptic(pole)[0], [0, 0, 1], atol=1e-12)


def test_queries_follow_each_release() -> None:
    assert "gaiadr4.sso_source" in positions_query(DR4)
    assert "gaiadr3.sso_orbits" in positions_query(DR3)
    assert "taxonomic_class" in types_query(DR4)
    with pytest.raises(UnmappedExtract):
        types_query(DR3)
    with pytest.raises(UnmappedExtract):
        positions_query(DR2)


def test_semi_major_axis_of_a_circular_orbit_is_its_radius() -> None:
    np.testing.assert_allclose(semi_major_axis(_circular(2.8)), [2.8])


def test_elements_give_back_the_starting_position() -> None:
    state = np.array([[2.0, 0.3, 0.1, 0.002, 0.011, 0.001]])
    orbit = orbital_elements(state, np.array([50.0]), 50.0)
    a, e, mean = orbit["a"][0], orbit["e"][0], orbit["mean"][0]
    anomaly = mean
    for _ in range(50):
        anomaly -= (anomaly - e * np.sin(anomaly) - mean) / (1 - e * np.cos(anomaly))
    x = a * (np.cos(anomaly) - e)
    y = a * np.sqrt(1 - e * e) * np.sin(anomaly)
    position = x * orbit["p"][0] + y * orbit["q"][0]
    np.testing.assert_allclose(position, state[0, :3], atol=1e-10)
