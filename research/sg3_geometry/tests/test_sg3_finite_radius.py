import numpy as np
import pytest

from research.sg3_geometry.sg3_finite_radius import (
    build_sg3,
    clearance_report,
    embed,
    hec_scale_for_feature,
    truss_corner_stiffness,
)


@pytest.mark.parametrize("level", [1, 2, 3])
def test_graph_counts_and_equal_member_lengths(level):
    vertices, edges = build_sg3(level)
    assert len(vertices) == (4 ** (level + 1) + 4) // 2
    assert len(edges) == 6 * 4**level

    points = embed(vertices, level)
    lengths = np.array([np.linalg.norm(points[a] - points[b]) for a, b in edges])
    np.testing.assert_allclose(lengths, 2.0**(-level), rtol=0, atol=2e-14)


@pytest.mark.parametrize("level", [1, 2, 3])
def test_nonincident_geometry_has_clearance(level):
    vertices, edges = build_sg3(level)
    report = clearance_report(embed(vertices, level), edges)
    assert report["minimum_nonincident_edge_axis_gap_over_edge_length"] == pytest.approx(
        1 / np.sqrt(2), abs=2e-12
    )
    assert report["maximum_alpha_before_any_unintended_capsule_contact"] == pytest.approx(
        1 / (2 * np.sqrt(2)), abs=2e-12
    )
    assert report["selected_alpha_fraction_of_contact_limit"] < 0.15


@pytest.mark.parametrize("level", [1, 2, 3])
def test_corner_condensed_truss_stiffness_is_positive_definite(level):
    result = truss_corner_stiffness(level, alpha=0.05)
    assert result["internal_dof_min_eigenvalue_over_E_L"] > 0
    assert min(result["C_over_E_eigenvalues"]) > 0
    assert result["stiffness_condition_number"] == pytest.approx(8.0, rel=2e-10)


def test_refinement_reduces_normalised_corner_stiffness_by_four():
    values = [
        truss_corner_stiffness(level, alpha=0.05)["Young_modulus_over_parent_solid_E_xyz"][0]
        for level in [1, 2, 3]
    ]
    assert values[0] / values[1] == pytest.approx(4.0, rel=2e-10)
    assert values[1] / values[2] == pytest.approx(4.0, rel=2e-10)


@pytest.mark.parametrize(
    ("level", "expected_outer_um"),
    [(1, 3.0), (2, 6.0), (3, 12.0)],
)
def test_150nm_feature_scale(level, expected_outer_um):
    result = hec_scale_for_feature(level, alpha=0.05, minimum_feature_nm=150.0)
    assert result["outer_edge_um"] == pytest.approx(expected_outer_um)
    assert result["member_length_um"] == pytest.approx(1.5)
    assert result["node_diameter_nm"] == pytest.approx(150.0)
