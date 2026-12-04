#!/usr/bin/env python3
"""Check E-SG3 release structure, legal notices and publication boundaries."""
from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = (
    "README.md", "LICENSE", "PATENTS.md", "IP_AND_LICENSING.md",
    "THIRD_PARTY_NOTICES.md", "CITATION.cff", "CHANGELOG.md",
    "docs/RESEARCH_STATUS.md", "docs/VALIDATION_ROADMAP.md",
    "docs/PRIOR_PUBLIC_DISCLOSURES.md", "docs/PRIOR_ART_GRAPH_COMPARISON.md",
    "patent/PATENT_DISCLOSURE_DRAFT_NOT_FILED.md",
    "patent/COUNSEL_REVIEW.md", "research/SG3_NANOLATTICE_RESEARCH_NOTE.md",
    "research/sg3_rigidity/sg3_isostatic_rigidity.py",
    "research/sg3_rigidity/sg3_rigidity_results.json",
    "research/sg3_rigidity/sg3_level1_topology.svg",
    "research/sg3_rigidity/tests/test_rigidity_audit.py",
    "research/sg3_rigidity/compare_prior_art_graph.py",
    "research/sg3_rigidity/prior_art_graph_comparison_results.json",
    "research/sg3_rigidity/tests/test_prior_art_graph_comparison.py",
    "research/graded_interface/README.md",
    "research/graded_interface/layered_impedance.py",
    "research/graded_interface/results.json",
    "research/graded_interface/reflection_screening.svg",
    "research/graded_interface/graded_stack_concept.svg",
    "research/graded_interface/SEA_COMPRESSION_CURVE_TEMPLATE.csv",
    "research/graded_interface/tests/test_layered_impedance.py",
    "research/sg3_geometry/README.md",
    "research/sg3_geometry/sg3_finite_radius.py",
    "research/sg3_geometry/requirements-cad.txt",
    "research/sg3_geometry/results.json",
    "research/sg3_geometry/sg3_finite_radius_projection.svg",
    "research/sg3_geometry/tests/test_sg3_finite_radius.py",
    "research/sg3_geometry/beam_frame_screen.py",
    "research/sg3_geometry/README_beam_frame.md",
    "research/sg3_geometry/beam_frame_results.json",
    "research/sg3_geometry/density_match_screening.json",
    "research/sg3_geometry/beam_frame_summary.svg",
    "research/sg3_geometry/tests/test_beam_frame_screen.py",
    "research/sg3_geometry/tests/test_density_match_screening.py",
    ".github/workflows/ci.yml",
)
REQUIRED_TEXT = {
    "docs/PRIOR_ART_GRAPH_COMPARISON.md": (
        "ebf24d55d30c06e7eb825636267d7dbb42fb4e7b",
        "identical_geometry_and_connectivity",
        "10.1007/s00158-026-04410-x",
    ),
    "LICENSE": (
        "Business Source License 1.1", "Additional Use Grant: None",
        "Change Date: December 3, 2030",
        "Change License: GNU General Public License version 2.0 only (GPL-2.0-only)",
        "The Licensor hereby grants you the right to copy, modify, create derivative",
    ),
    "PATENTS.md": (
        "No patent licence is granted by this repository",
        "does not identify a patent application number",
        "Do not describe E-SG3 as",
    ),
    "IP_AND_LICENSING.md": (
        "BUSL-1.1 is source-available, not read-only",
        "No patent licence is granted",
    ),
    "patent/PATENT_DISCLOSURE_DRAFT_NOT_FILED.md": (
        "NOT FILED", "not a patent application", "No claim of novelty",
    ),
}


def check_repository(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")

    for relative, phrases in REQUIRED_TEXT.items():
        path = root / relative
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        for phrase in phrases:
            if phrase not in content:
                errors.append(f"{relative}: missing required wording: {phrase}")

    license_path = root / "LICENSE"
    if license_path.is_file():
        content = license_path.read_text(encoding="utf-8")
        if content.count("Business Source License 1.1") < 2:
            errors.append("LICENSE: expected parameter heading and operative licence heading")
        if "Additional Use Grant: None" not in content:
            errors.append("LICENSE: no Additional Use Grant must be explicit")

    # Keep workstation metadata and confidential path names out of the public tree.
    forbidden_names = {".ds_store", "thumbs.db"}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix().lower()
        if path.name.lower() in forbidden_names:
            errors.append(f"generated/local artifact must not be committed: {relative}")
        if any(token in relative for token in ("private", "confidential", "not_for_publication")):
            errors.append(f"publication boundary violation: {relative}")

    return errors


def main() -> int:
    errors = check_repository()
    if errors:
        print("PUBLIC RELEASE CHECK: FAILED")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PUBLIC RELEASE CHECK: PASS")
    print(f"Checked {len(REQUIRED_FILES)} required files and licensing/patent notices.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
