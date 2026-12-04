import numpy as np
import pytest

from research.sg3_geometry.beam_frame_screen import (
    frame_corner_stiffness,
    local_euler_bernoulli_stiffness,
)


def test_local_beam_has_six_rigid_body_modes():
    stiffness = local_euler_bernoulli_stiffness(
        young_modulus=1.0, poisson_ratio=0.25,
        radius=0.025, length=0.5
    )
    eigenvalues = np.linalg.eigvalsh((stiffness + stiffness.T) / 2)
    assert np.sum(np.abs(eigenvalues) < eigenvalues[-1] * 1e-10) == 6
    assert np.all(eigenvalues[6:] > 0)


@pytest.mark.parametrize("level", [1, 2, 3])
def test_corner_condensed_frame_tensor_is_positive(level):
    result = frame_corner_stiffness(level, alpha=0.05, poisson_ratio=0.25)
    assert result["minimum_internal_stiffness_eigenvalue"] > 0
    assert min(result["C_over_E_eigenvalues"]) > 0
    assert result["condition_number"] == pytest.approx(
        {1: 7.809947984926565, 2: 7.854539208452781, 3: 7.902385210214943}[level],
        rel=1e-8
    )


def test_beam_frame_stiffness_exceeds_axial_only_reference():
    expected_x = [0.017018979457840967, 0.004271659141813579, 0.001070092477904183]
    for level, expected in zip((1, 2, 3), expected_x):
        result = frame_corner_stiffness(level, alpha=0.05, poisson_ratio=0.25)
        assert result["Young_modulus_over_parent_E_xyz"][0] == pytest.approx(
            expected, rel=1e-10
        )



def test_default_poisson_ratio_matches_recorded_reference():
    default = frame_corner_stiffness(2, alpha=0.05)
    explicit = frame_corner_stiffness(2, alpha=0.05, poisson_ratio=0.20)

    assert default["parent_poisson_ratio"] == pytest.approx(0.20)
    np.testing.assert_allclose(
        default["C_over_E"], explicit["C_over_E"], rtol=0, atol=1e-14
    )

def test_parent_poisson_ratio_sensitivity_is_small_in_selected_range():
    low = frame_corner_stiffness(2, alpha=0.05, poisson_ratio=0.20)
    high = frame_corner_stiffness(2, alpha=0.05, poisson_ratio=0.35)
    rel_change = abs(
        high["Young_modulus_over_parent_E_xyz"][0]
        - low["Young_modulus_over_parent_E_xyz"][0]
    ) / low["Young_modulus_over_parent_E_xyz"][0]
    assert rel_change < 1e-4
