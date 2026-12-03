#!/usr/bin/env python3
"""Apply E-SG3 finite-radius and beam-frame metadata updates to the repo root.

Run from the repository root after extracting the geometry overlay:
    python3 research/sg3_geometry/apply_overlay_metadata.py

The script is idempotent and refreshes the repository SHA256SUMS from the
existing manifest plus the files modified/added by this overlay.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path.cwd()

README_SECTION = r"""
## 10. Finite-radius geometry and beam-frame screening

A finite-radius E-SG3-T reference geometry now supplements the ideal graph-rigidity audit. It uses cylindrical members with radius-to-member-length ratio 0.05, spherical node caps, Boolean union and clipping to the outer regular tetrahedron. CAD union relative densities are 6.232% (level 1), 4.394% (level 2) and 2.738% (level 3). These values apply only to the stated reference CAD geometry.

Two mechanical screens are provided. The central-force axial model gives normalized directional stiffness ratios E_x/E = 0.0166608, 0.00416520 and 0.00104130 at levels 1–3. A separate rigid-jointed Euler–Bernoulli frame model, including axial extension, bending and torsion, gives E_x/E = 0.0170191, 0.00427174 and 0.00107012 for the same levels. Both are finite-cell reduced-order models, not continuum homogenization or measured material properties.

![E-SG3 finite-radius geometry screening summary](research/sg3_geometry/sg3_geometry_summary.svg)

![Axial-only versus rigid-jointed frame screening](research/sg3_geometry/beam_frame_summary.svg)

See [finite-radius geometry](research/sg3_geometry/README.md), [beam-frame assumptions and results](research/sg3_geometry/README_beam_frame.md), [geometry results](research/sg3_geometry/results.json), [beam-frame results](research/sg3_geometry/beam_frame_results.json), and the [20% relative-density matching screen](research/sg3_geometry/density_match_screening.json). Optional CAD dependencies are listed in research/sg3_geometry/requirements-cad.txt. The reference STEP/STL files and 150 nm scale scenario are included in the research directory.

Exact CAD union variants at 19.9604% and 20.0043% relative density were also generated for levels 1 and 2; level 3 remains unmatched. The 150 nm comparison is only a feature-size scenario informed by Jiang et al., *Science Advances* 11, eadw6632 (2025), DOI: [10.1126/sciadv.adw6632](https://doi.org/10.1126/sciadv.adw6632). Their 150 nm result refers to a feature/wall thickness in a different ceramic nanolattice, not a demonstrated E-SG3 strut.
"""

STATUS_SECTION = r"""
## Finite-radius geometry and mechanical screening (3 December 2026)

A parameterised E-SG3-T reference solid was constructed for levels 1–3 from cylindrical members and spherical node caps, Boolean-unioned and clipped to the outer regular tetrahedron. With radius/member-length ratio alpha = 0.05, the CAD union relative densities are 6.232%, 4.394% and 2.738%. STEP round-trip and watertight STL mesh checks passed for the exported reference solids.

Two independent reduced-order stiffness models are recorded: (1) a pin-jointed central-force axial-bar model and (2) a rigid-jointed Euler–Bernoulli frame model with axial extension, bending and torsion. Both use affine small-strain displacements at the four outer corners and static condensation of internal degrees of freedom. They are finite-cell model outputs, not periodic homogenization or measured material properties. The frame model omits explicit node solids and stress concentrations. Exact CAD density-matched variants near 20% were also calculated for levels 1 and 2; level 3 remains unmatched.

A 150 nm feature-size scenario is included only as a scale reference to published ceramic nanolattice work. It does not establish E-SG3 manufacturability or transfer another material's constitutive properties. Strength, toughness, buckling, damage and fracture remain unestablished. The level-1 and level-2 20% geometry variants support a future matched-volume-fraction comparison; no such level-3 geometry is claimed.
"""

DISCLOSURE_SECTION = r"""
## Subsequent technical disclosure — finite-radius E-SG3-T geometry and frame screening

The 3 December 2026 follow-on research package adds parameterised finite-radius E-SG3-T reference geometries for levels 1–3. It discloses the cylindrical-member and spherical-node reference geometry, Boolean union and tetrahedron clipping, CAD union relative-density values, geometric clearances, STEP/STL exchange checks, a central-force axial-truss screen and a rigid-jointed Euler–Bernoulli frame screen. It also contains CAD relative-density-matched variants near 20% for levels 1 and 2, plus a 150 nm feature-size and material-property scenario derived from published ceramic-nanolattice literature solely as a scale and constitutive-input comparison. These are model-specific screening outputs; they do not constitute experimental E-SG3 strength, damage tolerance, manufacturability or protective-performance results.
"""


def require(path: str) -> Path:
    target = ROOT / path
    if not target.is_file():
        raise FileNotFoundError(f"required repository file not found: {path}")
    return target


def append_once(path: str, marker: str, block: str) -> bool:
    target = require(path)
    text = target.read_text(encoding="utf-8")
    if marker in text:
        return False
    target.write_text(text.rstrip() + "\n\n" + block.strip() + "\n", encoding="utf-8")
    return True


def update_changelog() -> bool:
    path = require("CHANGELOG.md")
    text = path.read_text(encoding="utf-8")
    if "## 0.4.0 — 2026-12-03" in text:
        return False
    heading = "# Changelog\n\nAll notable project-publication changes are recorded here.\n"
    if heading not in text:
        raise ValueError("CHANGELOG.md header does not match the expected public-release format")
    section = """## 0.4.0 — 2026-12-03

- Add finite-radius E-SG3-T reference CAD modelling for levels 1–3 using cylindrical members, spherical node caps, Boolean union and tetrahedron clipping.
- Record CAD union relative densities, geometric clearances and STEP/STL round-trip validation.
- Add corner-condensed pin-jointed axial-truss and rigid-jointed Euler–Bernoulli frame screening with regression tests.
- Add CAD relative-density-matched variants near 20% for levels 1 and 2.
- Add a 150 nm feature-size and published-parent-material scenario, explicitly limited to a scale/constitutive-input comparison.

"""
    path.write_text(text.replace(heading, heading + "\n" + section, 1), encoding="utf-8")
    return True


def update_roadmap() -> bool:
    path = require("docs/VALIDATION_ROADMAP.md")
    text = path.read_text(encoding="utf-8")
    marker = "- [x] Generate finite-radius E-SG3-T reference geometry for levels 1–3;"
    if marker in text:
        return False
    heading = "## Gate 1 — geometry and CAD\n"
    if heading not in text:
        raise ValueError("Gate 1 heading not found in validation roadmap")
    tasks = (
        "- [x] Generate finite-radius E-SG3-T reference geometry for levels 1–3; calculate Boolean-union relative density and verify STEP/STL round trips for the stated reference geometry.\n"
        "- [x] Calculate graph clearances and run separate axial-truss and rigid-jointed beam-frame stiffness screens for the stated finite-cell boundary conditions.\n- [x] Generate CAD relative-density-matched variants near 20% for levels 1 and 2; level 3 remains unmatched.\n- [ ] Extend the exact 20% relative-density CAD match to level 3 and add manufacturing-tolerance sensitivity.\n"
    )
    path.write_text(text.replace(heading, heading + "\n" + tasks, 1), encoding="utf-8")
    return True


def update_release_checker() -> bool:
    path = require("scripts/check_release.py")
    text = path.read_text(encoding="utf-8")
    anchor = '    "research/graded_interface/tests/test_layered_impedance.py",\n'
    additions = [
        "research/sg3_geometry/README.md",
        "research/sg3_geometry/sg3_finite_radius.py",
        "research/sg3_geometry/requirements-cad.txt",
        "research/sg3_geometry/results.json",
        "research/sg3_geometry/sg3_geometry_summary.svg",
        "research/sg3_geometry/tests/test_sg3_finite_radius.py",
        "research/sg3_geometry/beam_frame_screen.py",
        "research/sg3_geometry/README_beam_frame.md",
        "research/sg3_geometry/beam_frame_results.json",
        "research/sg3_geometry/density_match_screening.json",
        "research/sg3_geometry/beam_frame_summary.svg",
        "research/sg3_geometry/tests/test_beam_frame_screen.py",
        "research/sg3_geometry/tests/test_density_match_screening.py",
    ]
    if '"research/sg3_geometry/beam_frame_screen.py"' in text:
        return False
    if anchor not in text:
        raise ValueError("graded-interface test anchor not found in release checker")
    inserted = anchor + "".join(f'    "{item}",\n' for item in additions)
    path.write_text(text.replace(anchor, inserted, 1), encoding="utf-8")
    return True


def refresh_root_manifest() -> int:
    manifest_path = require("SHA256SUMS")
    entries: dict[str, str] = {}
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.match(r"^([0-9a-f]{64})  \./(.+)$", line)
        if not match:
            raise ValueError(f"unrecognised SHA256SUMS entry: {line}")
        entries[match.group(2)] = match.group(1)

    changed_paths = [
        "README.md",
        "docs/RESEARCH_STATUS.md",
        "docs/VALIDATION_ROADMAP.md",
        "docs/PRIOR_PUBLIC_DISCLOSURES.md",
        "CHANGELOG.md",
        "scripts/check_release.py",
    ]
    for relative in changed_paths:
        file_path = require(relative)
        entries[relative] = hashlib.sha256(file_path.read_bytes()).hexdigest()

    geometry_root = require("research/sg3_geometry/sg3_finite_radius.py").parent
    for file_path in geometry_root.rglob("*"):
        if not file_path.is_file():
            continue
        relative = file_path.relative_to(ROOT).as_posix()
        entries[relative] = hashlib.sha256(file_path.read_bytes()).hexdigest()

    manifest_text = "".join(
        f"{digest}  ./{relative}\n"
        for relative, digest in sorted(entries.items())
    )
    manifest_path.write_text(manifest_text, encoding="utf-8")
    return len(entries)


def main() -> int:
    for path in (
        "README.md", "docs/RESEARCH_STATUS.md", "docs/VALIDATION_ROADMAP.md",
        "docs/PRIOR_PUBLIC_DISCLOSURES.md", "CHANGELOG.md",
        "scripts/check_release.py", "SHA256SUMS",
        "research/sg3_geometry/sg3_finite_radius.py",
        "research/sg3_geometry/beam_frame_screen.py",
    ):
        require(path)

    changes = {
        "README.md": append_once("README.md", "## 10. Finite-radius geometry and beam-frame screening", README_SECTION),
        "docs/RESEARCH_STATUS.md": append_once(
            "docs/RESEARCH_STATUS.md", "## Finite-radius geometry and mechanical screening", STATUS_SECTION
        ),
        "docs/PRIOR_PUBLIC_DISCLOSURES.md": append_once(
            "docs/PRIOR_PUBLIC_DISCLOSURES.md", "## Subsequent technical disclosure — finite-radius E-SG3-T geometry", DISCLOSURE_SECTION
        ),
        "CHANGELOG.md": update_changelog(),
        "docs/VALIDATION_ROADMAP.md": update_roadmap(),
        "scripts/check_release.py": update_release_checker(),
    }
    manifest_entries = refresh_root_manifest()
    for path, changed in changes.items():
        print(f"{'updated' if changed else 'already current'}: {path}")
    print(f"refreshed SHA256SUMS: {manifest_entries} file entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
