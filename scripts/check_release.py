#!/usr/bin/env python3
"""Check E-SG3 release structure, legal notices and publication boundaries."""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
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
CHECKSUM_MANIFESTS = (
    "SHA256SUMS",
    "research/sg3_geometry/SHA256SUMS",
    "research/sg3_geometry/beam_frame_SHA256SUMS",
)

REQUIRED_TEXT = {
    "docs/PRIOR_ART_GRAPH_COMPARISON.md": (
        "ebf24d55d30c06e7eb825636267d7dbb42fb4e7b",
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


def check_checksum_manifest(root: Path, relative: str) -> list[str]:
    errors: list[str] = []
    manifest = root / relative

    if not manifest.is_file():
        return [f"missing checksum manifest: {relative}"]

    seen: set[str] = set()
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [f"cannot read checksum manifest {relative}: {exc}"]

    for line_number, line in enumerate(lines, start=1):
        if not line:
            continue

        parts = line.split("  ", 1)
        if len(parts) != 2:
            errors.append(
                f"{relative}:{line_number}: malformed checksum entry"
            )
            continue

        expected, declared_path = parts
        if len(expected) != 64 or any(
            char not in "0123456789abcdef" for char in expected
        ):
            errors.append(
                f"{relative}:{line_number}: invalid SHA-256 value"
            )
            continue

        target_path = Path(declared_path.removeprefix("./"))
        if target_path.is_absolute():
            errors.append(
                f"{relative}:{line_number}: absolute path is not allowed"
            )
            continue

        try:
            target = (root / target_path).resolve()
            target.relative_to(root.resolve())
        except (OSError, ValueError):
            errors.append(
                f"{relative}:{line_number}: path escapes repository"
            )
            continue

        key = target_path.as_posix()
        if key in seen:
            errors.append(
                f"{relative}:{line_number}: duplicate path {key}"
            )
            continue
        seen.add(key)

        if not target.is_file():
            errors.append(
                f"{relative}:{line_number}: missing file {key}"
            )
            continue

        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(
                f"{relative}:{line_number}: SHA-256 mismatch for {key}"
            )

    if not seen:
        errors.append(f"empty checksum manifest: {relative}")

    return errors


def check_repository(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    for manifest in CHECKSUM_MANIFESTS:
        errors.extend(check_checksum_manifest(root, manifest))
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

    # Freeze the externally reproduced geometry comparison as a release-integrity datum.
    result_path = root / "research/sg3_rigidity/prior_art_graph_comparison_results.json"
    if result_path.is_file():
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid prior-art comparison JSON: {exc}")
        else:
            expected = {
                "level": 3,
                "generated_vertex_count": 130,
                "source_vertex_count": 130,
                "generated_edge_count": 384,
                "source_edge_count": 384,
                "edge_set_symmetric_difference_count": 0,
                "source_rigidity_matrix_shape": [384, 390],
                "source_rigidity_matrix_numerical_rank": 384,
                "source_rigidity_matrix_right_nullity": 6,
                "source_file_sha256": "c28f8feffedbd513ec14dddd3fa13a0fe83026583d3e38b81ef30a351881ade6",
                "coordinates_congruent_up_to_rigid_transform_and_scale": True,
                "edges_identical_after_node_mapping": True,
                "identical_geometry_and_connectivity": True,
                "source_has_only_six_rigid_body_modes": True,
            }
            for key, value in expected.items():
                if result.get(key) != value:
                    errors.append(
                        f"prior-art comparison result mismatch: {key} "
                        f"(expected {value!r}, got {result.get(key)!r})"
                    )
            if result.get("coordinate_max_residual_source_units", float("inf")) > result.get(
                "coordinate_tolerance_source_units", -1.0
            ):
                errors.append("prior-art comparison coordinate residual exceeds tolerance")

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
