# Changelog

All notable project-publication changes are recorded here.

## 0.5.0 — 2026-12-04

- Add a reproducible coordinate/connectivity comparison between recursive SG3 level 3 and the authors' public Sierpiński tetrahedral truss dataset.
- Record the 130-node / 384-edge exact match, source-data SHA-256 and independent numerical rigidity-matrix rank calculation.
- Record the 18 December 2025 data disclosure and 8 September 2026 structural eigenmode paper; narrow novelty statements for the base graph.
- Clarify that the Euler–Bernoulli beam-frame calculation is a reduced-order beam finite-element screen, not solid/shell continuum qualification.
- Correct research-status and validation-roadmap statements to distinguish existing finite-radius reference CAD from unfinished manufacturing-ready geometry and physical validation.
- Extend release-integrity checks to validate the prior-art report, recorded numerical results, comparator and tests.

## 0.4.0 — 2026-12-03

- Add finite-radius E-SG3-T reference CAD modelling for levels 1–3 using cylindrical members, spherical node caps, Boolean union and tetrahedron clipping.
- Record CAD union relative densities, geometric clearances and STEP/STL round-trip validation.
- Add corner-condensed pin-jointed axial-truss and rigid-jointed Euler–Bernoulli frame screening with regression tests.
- Add CAD relative-density-matched variants near 20% for levels 1 and 2.
- Add a 150 nm feature-size and published-parent-material scenario, explicitly limited to a scale/constitutive-input comparison.


## 0.3.0 — 2026-12-03

- Add a reproducible 1D normal-incidence acoustic impedance screening model for a hypothetical graded interface.
- Record sourced B4C, SiC and 6061-T6 screening inputs plus an explicitly uncertain UHMWPE small-strain proxy.
- Add reflected/transmitted-energy outputs, SVG figures and regression tests.
- Add a measured-curve SEA calculator; no E-SG3 SEA value is claimed without specimen data.

## 0.2.0 — 2026-12-03

- Establish public E-SG3 project landing page and evidence boundaries.
- Add BUSL-1.1 source-available licence with no Additional Use Grant.
- Add patent-rights reservation and public-disclosure register.
- Add validation roadmap and release-integrity CI.
- Publish the preliminary SG3 rigidity audit, reproducible script, numerical results and research note.
- Publish a clearly marked, not-filed preliminary patent disclosure and counsel-review memo.
- Expand CI to install scientific dependencies and run all pytest regressions.
