# Prior public technical disclosures relevant to E-SG3

**Audit date:** 4 December 2026. This is a limited public-source and repository-history record, not a legal novelty opinion or a complete worldwide prior-art search.

## External Sierpiński tetrahedral truss prior art

| Public source | Content | Date | Relevance |
|---|---|---|---|
| [Symmetric-Truss-Geometry-Data](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data), [`SierpińskiTetrahedralTruss_Data.mat`](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data/blob/main/Sierpi%C5%84skiTetrahedralTruss_Data.mat) | Public MATLAB data for the Sierpiński tetrahedral truss, including node coordinates (`coord`), element connectivity (`conn`), DOF fixities and symmetry orbits | **18 December 2025**, public commit [`ebf24d55d30c06e7eb825636267d7dbb42fb4e7b`](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data/commit/ebf24d55d30c06e7eb825636267d7dbb42fb4e7b) | Earlier public disclosure of the level-3 geometric graph and connectivity |
| Sun and Khandelwal, “Group-theoretic optimization framework for symmetric structures: simple/multiple eigenmode classification and tracking,” *Structural and Multidisciplinary Optimization* 69, article 211 (2026), [DOI 10.1007/s00158-026-04410-x](https://doi.org/10.1007/s00158-026-04410-x) | Section 3.2 studies a (T_d)-symmetric Sierpiński tetrahedral axial-member truss for structural eigenmode classification and optimisation | **8 September 2026**, published online | Prior structural-vibration use of the same level-3 topology; not an SU(2) graph-connection trace-moment calculation |

The external MATLAB file used in our comparison has SHA-256 `c28f8feffedbd513ec14dddd3fa13a0fe83026583d3e38b81ef30a351881ade6`. After rigid alignment, uniform scaling and node relabelling, all 130 nodes match and all 384 undirected edges match exactly; the edge-set symmetric difference is zero and the maximum coordinate residual is approximately (6.7\times10^{-12}) cm. Rebuilt from the external `coord` and `conn` arrays, its central-force rigidity matrix has numerical rank 384 and six rigid-body modes. See [PRIOR_ART_GRAPH_COMPARISON.md](PRIOR_ART_GRAPH_COMPARISON.md) for the method and full recorded result.

## Existing SG3 baseline disclosed before this repository

| Public repository | Relevant content | Observed commit | Commit date (UTC) |
|---|---|---|---|
| [RFT-SIRM/Evgeny-Theorem](https://github.com/RFT-SIRM/Evgeny-Theorem) | `src/graph/sg_simplex_graph.py`: recursive Sierpiński simplex graph construction, including dimension 3 | `77082d10d9cffe4526e6e6709ce9a2cdffba0deb` | 2026-12-01 01:29:13 |
| [RFT-SIRM/RFT-QPU-Sierpinski](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski) | `engineering/physical_prototype/src/rft_qpu/sg3.py` and SG3 architecture/results | `379ee43c68d0250caabde0937a02f3fd8c98f8df` | 2026-12-02 13:09:02 |
| [RFT-SIRM/Evgeny-Theorem](https://github.com/RFT-SIRM/Evgeny-Theorem) | `docs/SG3D_H4_DEFECT.md`, `docs/SG3D_H6_DEFECT.md` and related finite certificates | `c68290c1fb5cfd5ca994a9a13cdc8bfa2edb6563` | 2026-12-03 01:40:32 |
| [RFT-SIRM/Evgeny-Theorem](https://github.com/RFT-SIRM/Evgeny-Theorem) | Updated SG3 H4 arbitrary-axis material | `58d8b44e74789d334287a848cfb1d972bc412b9a` | 2026-12-03 11:59:47 |

## New E-SG3 material disclosed in this repository

The following materials are included in the initial E-SG3 public commit:

- a preliminary bar-and-joint rigidity audit for SG3 levels 1–3;
- an exact 18-by-24 body-joint constraint calculation and the recorded nonzero minor;
- the one-bar-removal infinitesimal-mechanism check;
- a first-order relative-density estimate with stated omissions;
- proposed E-SG3-T, E-SG3-S and E-SG3-I research directions;
- the preliminary invention disclosure and patent-counsel review checklist.

The GitHub commit timestamp should be treated as the public-release record for these specific files. This register must be updated for subsequent technical disclosures.

## Subsequent technical disclosure — graded-interface screening

The 3 December 2026 E-SG3 update publishes a first-pass one-dimensional normal-incidence acoustic transfer-matrix screen, the selected reference material inputs, a hypothetical eight-step logarithmic impedance profile, its numerical reflection/transmission outputs, SVG figures and a data-driven SEA calculation routine. The disclosure is a screening method and parameterized study, not an enabling specification of a qualified protective laminate or a measured E-SG3 material. The exact release commit is recorded in the Git history.

## Interpretation

The SG3 graph, its recursive tetrahedral construction, and the linked ideal graph/QPU formulations must be treated as existing public disclosures. This project does not claim novelty in those previously published facts or source materials.

The newly published mechanical note is a preliminary kinematic analysis, not a complete enabling specification of an optimized material. It may nevertheless be relevant prior art against later patent claims. Potentially patentable subject matter, if any, must be distinguished from all earlier disclosures and evaluated through a focused prior-art search, inventorship/ownership review and jurisdiction-specific patent advice.

This register includes the external dataset and paper identified above, and the reviewed RFT-SIRM GitHub history. It is not exhaustive: it does not cover all papers, patents, talks, private disclosures, offers for sale, demonstrations, third-party repositories or other public sources. The exact level-3 graph match excludes novelty claims over that base geometry and its conventional structural-vibration use; it does not establish that the cited paper contains the separate SU(2) graph-operator trace identities in Evgeny-Theorem.

## Subsequent technical disclosure — finite-radius E-SG3-T geometry and frame screening

The 3 December 2026 follow-on research package adds parameterised finite-radius E-SG3-T reference geometries for levels 1–3. It discloses the cylindrical-member and spherical-node reference geometry, Boolean union and tetrahedron clipping, CAD union relative-density values, geometric clearances, STEP/STL exchange checks, a central-force axial-truss screen and a rigid-jointed Euler–Bernoulli frame screen. It also contains CAD relative-density-matched variants near 20% for levels 1 and 2, plus a 150 nm feature-size and material-property scenario derived from published ceramic-nanolattice literature solely as a scale and constitutive-input comparison. These are model-specific screening outputs; they do not constitute experimental E-SG3 strength, damage tolerance, manufacturability or protective-performance results.
