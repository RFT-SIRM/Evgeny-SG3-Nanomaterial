import math
import unittest

from research.graded_interface.layered_impedance import (
    Material,
    analyze_pair,
    longitudinal_speed_isotropic,
    reflection_coefficient,
    sea_from_stress_strain,
    stack_coefficients,
)


class TestLayeredImpedance(unittest.TestCase):
    def setUp(self):
        self.front = Material("front", 2500.0, 14500.0, "test", "test")
        self.back = Material("back", 2700.0, 6430.0, "test", "test")

    def test_interface_reflection(self):
        expected = (self.back.impedance_pa_s_m - self.front.impedance_pa_s_m) / (
            self.back.impedance_pa_s_m + self.front.impedance_pa_s_m
        )
        self.assertAlmostEqual(reflection_coefficient(
            self.front.impedance_pa_s_m, self.back.impedance_pa_s_m), expected)
        row = stack_coefficients(self.front, self.back, [], 0.7)
        self.assertAlmostEqual(row["reflection_energy_fraction"], expected**2, places=12)
        self.assertAlmostEqual(row["reflection_energy_fraction"] + row["transmission_energy_fraction"], 1.0, places=12)

    def test_zero_thickness_gradient_limit(self):
        # A finite gradient at q=0 has identity layer matrices and tends to the abrupt interface.
        result = analyze_pair(self.front, self.back, n_layers=8, q_max=0.0, samples=1)
        row = result["q_sweep"][0]
        self.assertAlmostEqual(row["graded_reflection_energy_fraction"],
                               row["abrupt_reflection_energy_fraction"], places=12)

    def test_lossless_energy_conservation(self):
        result = analyze_pair(self.front, self.back, n_layers=8, q_max=2.0, samples=41)
        self.assertLess(result["max_lossless_energy_balance_error"], 1e-10)

    def test_isotropic_longitudinal_speed(self):
        c = longitudinal_speed_isotropic(1.0e9, 0.46, 935.0)
        self.assertGreater(c, 0.0)
        self.assertTrue(math.isfinite(c))

    def test_sea_linear_curve(self):
        # sigma = 10*eps MPa on [0, 0.5], area = 1.25 MPa; rho=1 g/cc -> 1.25 J/g.
        result = sea_from_stress_strain([0.0, 0.5], [0.0, 5.0], 1000.0, 0.5)
        self.assertAlmostEqual(result["volumetric_energy_absorption_MJ_m3"], 1.25, places=12)
        self.assertAlmostEqual(result["sea_J_g"], 1.25, places=12)


if __name__ == "__main__":
    unittest.main()
