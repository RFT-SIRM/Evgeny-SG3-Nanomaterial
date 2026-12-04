# Exact graph comparison with prior Sierpiński-truss work

**Audit date:** 4 December 2026  
**Scope:** public geometry/data comparison and correction of the research evidence boundary. This is not a legal novelty opinion or a complete prior-art search.

## Finding

The level-3 graph and geometric embedding used by this repository are identical, up to an orthogonal coordinate transform (which may include reflection) and uniform scale, to the Sierpiński tetrahedral truss in the public data accompanying Sun and Khandelwal's structural eigenmode-optimisation work.

This is a numerical coordinate-and-connectivity comparison, not a visual resemblance:

| Check | Recursive E-SG3 model | Authors' public dataset |
|---|---:|---:|
| Nodes | 130 | 130 |
| Axial members / graph edges | 384 | 384 |
| Maximum coordinate residual after fit | — | 6.6631e-12 cm |
| Undirected edge-set symmetric difference | — | 0 |
| Central-force rigidity matrix | — | 384 × 390 |
| Numerical rank from authors' coordinates/connectivity | — | 384 |
| Right nullity | — | 6 (rigid-body modes only) |

All 130 node matches are unique. Every one of the 384 undirected edges agrees after applying the recovered node mapping; there are no missing or extra edges. The fitted scale is 1959.5917942265412 source-coordinate units per unit edge of the generated regular tetrahedron. The source data README specifies centimetres; its median member length is 244.94897427831765 cm. The maximum residual is much smaller than the declared tolerance of 2.4495e-6 cm.

The source-data rigidity matrix was independently rebuilt from its own `coord` and `conn` arrays using the same normalized central-force row convention as the E-SG3 audit. Its rank is 384, leaving six infinitesimal rigid-body modes. This is a numerical first-order kinematic audit, not a proof of finite-displacement rigidity, and not a result claimed by the source paper.

Machine-readable output: [`prior_art_graph_comparison_results.json`](../research/sg3_rigidity/prior_art_graph_comparison_results.json). Reproduction code: [`compare_prior_art_graph.py`](../research/sg3_rigidity/compare_prior_art_graph.py). The regression tests exercise rotated/reflected, rescaled and renumbered synthetic data, and reject a deliberately altered edge. CI does not download third-party data.

## Sources and chronology

1. **Public geometry dataset:** Shiyao Sun's [Symmetric-Truss-Geometry-Data repository](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data), file [`SierpińskiTetrahedralTruss_Data.mat`](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data/blob/main/Sierpi%C5%84skiTetrahedralTruss_Data.mat). The file was added in public commit [`ebf24d55d30c06e7eb825636267d7dbb42fb4e7b`](https://github.com/ShiyaoSun123/Symmetric-Truss-Geometry-Data/commit/ebf24d55d30c06e7eb825636267d7dbb42fb4e7b), dated **18 December 2025**. Downloaded-file SHA-256: `c28f8feffedbd513ec14dddd3fa13a0fe83026583d3e38b81ef30a351881ade6`. The dataset README defines `coord` as node coordinates in cm, `conn` as element connectivity, `fixity` as fixed/free translational DOFs, and `ele_orbits` as symmetry orbits of members.
2. **Structural study:** Shiyao Sun and Kapil Khandelwal, “Group-theoretic optimization framework for symmetric structures: simple/multiple eigenmode classification and tracking,” *Structural and Multidisciplinary Optimization* 69, article 211 (2026), [DOI 10.1007/s00158-026-04410-x](https://doi.org/10.1007/s00158-026-04410-x), published online **8 September 2026**. Section 3.2 identifies a Sierpiński tetrahedral truss with Td symmetry, constructed by recursive tetrahedral subdivision with axial members, and considers classification/optimisation of threefold-degenerate structural eigenfrequencies.

The geometry dataset is publicly dated before the article and before the December 2026 E-SG3 nanolattice release. The 2026 paper is an additional, later scholarly disclosure of structural use and eigenmode optimisation; the 2025 dataset is the earlier geometry disclosure found in this audit.

## Relation to Evgeny's theorem and to E-SG3

The prior-art result must be stated narrowly and accurately:

- **What is shared:** the level-3 three-dimensional Sierpiński-tetrahedral graph, its straight-member embedding and the corresponding connectivity. The same 130-node, 384-member topology was already present in the public dataset, and the paper uses it as a structural vibration example. This project must not claim invention of that graph or the structural-vibration use documented in the cited paper.
- **What the paper studies:** a conventional structural stiffness/mass eigenproblem, group-representation classification of Td-symmetric modes and optimisation of repeated natural frequencies. It is not an SU(2)-valued graph connection trace-moment calculation.
- **What the paper does not establish in the inspected source:** the dimension-parametric SG_d(m) SU(2) trace identities in Evgeny-Theorem, their written combinatorial proofs, their Lean-checked count lemmas, or the finite-radius E-SG3 CAD and reduced-order mechanical screening package.
- **What our theorem does not establish:** elastic modulus, strength, toughness, buckling load, fatigue life, energy absorption or manufacturability. The mechanical models in this repository require their own assumptions, validation and evidence.

In [Evgeny-Theorem](https://github.com/RFT-SIRM/Evgeny-Theorem), `src/graph/sg_simplex_graph.py` defines the dimension-parametric recursive graph SG_d(m). `formalization/EvgenyTheorem/SimplexCounts.lean` checks the combinatorial count identities in Lean. The SG3 H4 note and its companion written proof concern the SU(2) graph operator; the written all-level H4 argument is explicitly not described as a Lean-kernel theorem. These proof boundaries must not be collapsed into a claim that all SG3 mechanical results follow from the theorem.

The E-SG3 numerical rigidity audit, finite-radius CAD and axial/beam-frame screens are separate mechanical contributions. The all-level body-joint induction argument is a written mechanical proof sketch, not part of the SU(2) theorem's Lean formalisation and not yet independently reviewed. It should be cited as such.

## Consequence for novelty and publication claims

The exact level-3 graph and its structural-vibration use are prior art. Any future novelty statement must be narrowed to a concrete contribution that is both not disclosed in the located prior art and supported by reproducible evidence (for example, a separately defined theorem/operator result or a specifically dimensioned finite-radius architecture and validation result). No legal conclusion is made here about patentability, ownership or inventorship. A broader paper and patent search and jurisdiction-specific review by qualified counsel remain necessary.

## Reproduction

Install the repository root requirements, download the authors' MATLAB file from the data link above, then run from the repository root:

```bash
python research/sg3_rigidity/compare_prior_art_graph.py \
  /path/to/SierpińskiTetrahedralTruss_Data.mat \
  --output research/sg3_rigidity/prior_art_graph_comparison_results.json
```

The third-party `.mat` file is not redistributed here. The committed JSON is the recorded output for the downloaded file with the SHA-256 printed above.
