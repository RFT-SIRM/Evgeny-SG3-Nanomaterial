# Evgeny-SG3-Nanomaterial

**Project designation:** E-SG3  
**Full working name:** Evgeny–Sierpiński Tetrahedral Nanolattice  
**Research status:** computational concept; no fabricated or experimentally validated specimen is claimed.

E-SG3 investigates whether a recursively assembled three-dimensional tetrahedral framework can serve as the geometric basis for an architected ceramic or carbon nanolattice, and whether shell reinforcement or interpenetrating networks can improve mechanical performance at matched relative density.

> **Evidence boundary.** The SG3 graph and ideal graph-operator work already exist in the linked RFT-SIRM projects. The mechanical results in this repository are a preliminary central-force bar-and-joint rigidity audit. They are not finite-element results, material strength measurements, fracture-toughness data, fatigue results, or proof of manufacturability. No new chemical element or new chemical composition is claimed.

## Current results

The SG3 graph counts are

\[
V_m=\frac{4^{m+1}+4}{2},\qquad E_m=6\cdot4^m,
\]

so the ideal central-force framework is count-isostatic: \(E_m=3V_m-6\). The numerical rigidity-matrix audit reports rank \(3V_m-6\) for levels 1–3 (10/24, 34/96 and 130/384 vertices/edges respectively). Removing one level-1 member increases the infinitesimal nullity from six rigid-body modes to seven modes. An exact 18-by-24 body-joint constraint calculation reports rank 18 and a nonzero minor \(-\sqrt{2}/1024\). The recursive all-level interpretation is a mathematical argument in the research note, not yet a Lean formalization or independent peer-reviewed result.

The first design variants under investigation are:

- **E-SG3-T:** baseline tetrahedral bar framework;
- **E-SG3-S:** shell-reinforced framework with material-specific node transitions;
- **E-SG3-I:** interpenetrating framework intended to add alternate load paths.

The shell and interpenetrating variants are concepts, not completed CAD designs. No performance advantage is claimed. The next valid comparison is a mesh-converged mechanical study against octet and Diamond/I-WP lattices at matched relative density, feature size and loading protocol.

## Research package

- [`research/SG3_NANOLATTICE_RESEARCH_NOTE.md`](research/SG3_NANOLATTICE_RESEARCH_NOTE.md) — full preliminary research note and validation plan.
- [`research/sg3_rigidity/sg3_isostatic_rigidity.py`](research/sg3_rigidity/sg3_isostatic_rigidity.py) — reproducible graph, geometry and rigidity-matrix calculation.
- [`research/sg3_rigidity/sg3_rigidity_results.json`](research/sg3_rigidity/sg3_rigidity_results.json) — recorded numerical output.
- [`research/sg3_rigidity/sg3_level1_topology.svg`](research/sg3_rigidity/sg3_level1_topology.svg) — level-1 topology diagram.
- [`patent/PATENT_DISCLOSURE_DRAFT_NOT_FILED.md`](patent/PATENT_DISCLOSURE_DRAFT_NOT_FILED.md) — preliminary invention disclosure; **not filed** and not a patent.
- [`patent/COUNSEL_REVIEW.md`](patent/COUNSEL_REVIEW.md) — prior-disclosure, inventorship and patent-strategy checklist.

## Reproduce the mechanical audit

Use Python 3.11 or newer and install the scientific dependencies:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python research/sg3_rigidity/sg3_isostatic_rigidity.py
```

The `pytest` suite covers the release metadata and three mechanical regression checks. The audit is a kinematic rigidity calculation for ideal pin-jointed bars. It does not model member bending, buckling, material constitutive behaviour, defects beyond the stated single-bar deletion, fracture, thermal effects, or process variation.

## Intellectual property and licence

This repository is publicly visible under **Business Source License 1.1 (BUSL-1.1)**, with `Additional Use Grant: None`, a stated Change Date of 3 December 2030, and `GPL-2.0-only` as the Change License. BUSL-1.1 is source-available and is **not** a read-only licence: its standard terms permit copying, modification, derivative works, redistribution and non-production use. Production use of the Licensed Work is not granted during the initial BUSL term. Consult the complete [`LICENSE`](LICENSE), [`IP_AND_LICENSING.md`](IP_AND_LICENSING.md) and qualified counsel before relying on the licence for physical manufacturing or commercial exploitation.

Patent rights are separate from copyright licensing. [`PATENTS.md`](PATENTS.md) reserves patent rights to their lawful owner and grants no patent licence. The invention-disclosure document is marked **not filed**. This repository does not claim “patented” or “patent pending” status. Public disclosure can affect patent rights; see [`docs/PRIOR_PUBLIC_DISCLOSURES.md`](docs/PRIOR_PUBLIC_DISCLOSURES.md) and the USPTO guidance linked in the patent documents.

GitHub's own Terms of Service permit users to view and fork public repositories through GitHub. A BUSL licence does not convert a public repository into a technically read-only page; see the [GitHub Terms of Service](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service).

## Related RFT-SIRM projects

- [Evgeny-Theorem](https://github.com/RFT-SIRM/Evgeny-Theorem) — recursive graph operators, SU(2) transport and spectral trace results.
- [Phi-Genesis](https://github.com/RFT-SIRM/Phi-Genesis) — Schur recursion and rigorous spectral analysis for a distinct graph operator.
- [RFT-QPU-Sierpinski](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski) — SG3 graph construction and ideal finite-graph/QPU numerical infrastructure.

These mathematical results motivate this material programme but do not automatically imply mechanical properties. A physical or phononic model requires its own constitutive assumptions, derivation, simulation and experimental validation.

## Status and contact

The current public record is a research concept and numerical audit only. No specimen, FEM qualification, patent application number or granted patent is asserted. For commercial, production, manufacturing, assignment or patent-licensing enquiries, contact the repository owner through the RFT-SIRM organisation. No commercial or patent permission is granted merely by viewing the repository.
