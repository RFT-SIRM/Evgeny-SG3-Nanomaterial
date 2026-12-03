import json
from pathlib import Path

import pytest


RESULTS = json.loads(
    (Path(__file__).resolve().parents[1] / "density_match_screening.json")
    .read_text(encoding="utf-8")
)


@pytest.mark.parametrize("row", RESULTS["levels"])
def test_cad_relative_density_matches_twenty_percent_target(row):
    assert row["CAD_solid_valid"] is True
    assert row["CAD_single_connected_solid"] is True
    assert row["CAD_relative_density"] == pytest.approx(0.20, abs=5e-4)


@pytest.mark.parametrize("row", RESULTS["levels"])
def test_matched_density_radii_remain_below_geometric_contact_limit(row):
    assert row["fraction_of_geometric_contact_alpha_limit"] < 1.0
    assert row["member_diameter_over_member_length"] == pytest.approx(
        2 * row["alpha_radius_over_member_length"]
    )


def test_level_three_is_explicitly_not_claimed_as_density_matched():
    assert "level 1 and 2 only" in RESULTS["status"]
    assert [row["level"] for row in RESULTS["levels"]] == [1, 2]
