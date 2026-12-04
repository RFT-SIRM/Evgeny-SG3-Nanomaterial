# E-SG3 — preliminary invention disclosure (NOT FILED)

**Working title:** Shell-reinforced and defect-resilient tetrahedral architected nanolattice based on a recursively assembled SG3 framework\
**Project designation:** E-SG3 / Evgeny–Sierpiński Tetrahedral Nanolattice\
**Prepared:** 3 December 2026\
**Status:** public preliminary invention-disclosure draft; **not a patent application and not filed**\
**Proposed inventor attribution in project records:** Evgeny Zaprudnov; legal inventorship must be independently determined for each claim.

> **Important.** This document does not create a patent, patent-pending status, priority date, application number, exclusivity or a right to stop others. It is an engineering disclosure outline. The SG3 graph geometry and related mathematical/QPU work were already publicly disclosed in related RFT-SIRM repositories. The present work has not yet produced a dimensioned shell-reinforced or interpenetrating material design, a validated fabrication process, FEM results or physical test data. No claim of novelty, inventive step, non-obviousness, strength improvement or patentability is made.

## 1. Technical field

Three-dimensional architected materials, including tetrahedral cellular solids, shell-and-strut lattices, hierarchical frameworks and ceramic or carbon nanolattices.

## 2. Technical problem under investigation

A lightweight three-dimensional lattice can be kinematically rigid while remaining sensitive to member loss, local buckling, brittle fracture, node stress concentration, geometric imperfection and manufacturing variability. The research programme investigates whether a tetrahedral hierarchical framework can be combined with material-specific node transitions, shell reinforcement or redundant interpenetrating sub-networks to improve a measurable mechanical objective at matched relative density.

## 3. Existing public baseline and excluded subject matter

The recursive SG3 graph, its level counts, ideal coordinates and related graph-operator models are already available in public sources. In particular, the authors' `SierpińskiTetrahedralTruss_Data.mat` dataset was publicly added on 18 December 2025. Our numerical coordinate/connectivity comparison finds the same level-3 graph: all 130 nodes match after rigid alignment and uniform scaling, and all 384 undirected edges are identical. Sun and Khandelwal's structural eigenmode paper was published online on 8 September 2026 and studies this Sierpiński tetrahedral truss as a conventional axial-member structure. See [`../docs/PRIOR_ART_GRAPH_COMPARISON.md`](../docs/PRIOR_ART_GRAPH_COMPARISON.md) and [`../docs/PRIOR_PUBLIC_DISCLOSURES.md`](../docs/PRIOR_PUBLIC_DISCLOSURES.md). This draft does not claim invention of:

- the Sierpiński tetrahedron or its recursive graph;
- the known vertex/edge/cell counts or public coordinate construction;
- the previously published SU(2) graph operator or spectral trace results;
- high-entropy ceramic compositions or carbon nanolattice compositions taken from published literature;
- generic shell lattices, generic interpenetrating lattices, or generic node fillets.

A future claim must identify concrete technical limitations that distinguish the claimed embodiment from this public baseline and from other prior art.

## 4. Present preliminary technical disclosure

### 4.1 Baseline framework

For refinement level \(m\), the SG3 graph has

\[
V_m=\frac{4^{m+1}+4}{2},\qquad E_m=6\cdot4^m,
\]

and therefore \(E_m=3V_m-6\). The preliminary model treats each graph edge as an ideal central-force bar and each shared vertex as a pin joint. A numerical rigidity-matrix calculation reports rank \(3V_m-6\) at levels 1, 2 and 3. An exact body-joint constraint calculation for four rigid tetrahedral sub-frameworks reports an 18-by-24 matrix of rank 18 and a nonzero 18-by-18 minor with determinant \(-\sqrt{2}/1024\). Removing one level-1 member introduces one additional infinitesimal mode in the numerical model.

This supports a preliminary kinematic description of the ideal graph. It does not establish stiffness, strength, toughness, buckling resistance, fatigue life or damage tolerance.

### 4.2 Candidate material architecture variants

The project records three research directions:

1. **E-SG3-T — baseline:** a three-dimensional tetrahedral bar framework following the public SG3 connectivity.
2. **E-SG3-S — shell reinforced:** a future design in which selected or all members are expanded into thin-walled shells and the nodes use material-specific smooth transitions. The shell layout, thickness map, fillet radii and connection geometry are not yet dimensioned.
3. **E-SG3-I — interpenetrating:** a future design in which two or more offset SG3 sub-networks are mechanically joined to provide alternate load paths. The relative offset, joining locations, interfaces and member map are not yet specified.

These are concepts, not completed embodiments. They cannot currently support broad claims to a specific structure or a proven technical effect.

### 4.3 Candidate material families

High-entropy oxide ceramics and pyrolytic carbon are identified as literature-informed candidates for comparative study. Neither is claimed as a new E-SG3 chemical composition. Material parameters must be taken from traceable primary sources or measured for the selected process. No material performance data are reported for an E-SG3 specimen.

## 5. Proposed development work needed to define a patentable embodiment

1. Generate dimensioned CAD for the baseline and at least one modified variant, including node geometry, member cross-section, shell thickness, fillets, interfaces and manufacturing tolerances.
2. Identify a concrete local modification that addresses the baseline's one-member-loss mechanism without merely restating generic reinforcement.
3. Compute exact relative density from CAD union volume, including node and overlap volumes.
4. Run mesh-converged linear and geometrically nonlinear FEM with imperfections, local buckling, material constitutive law, node failure and fracture/damage model.
5. Compare octet, Diamond/I-WP and E-SG3 at matched relative density, feature size, material model, boundary conditions and loading protocol.
6. Fabricate at least one specimen and measure its geometry, compression response and failure mode; report uncertainty and repeatability.
7. Define a reproducible manufacturing process including lithography/printing route, material deposition or conversion, debinding/sintering, shrinkage compensation and post-processing as applicable.
8. Complete patentability, novelty, inventive-step, freedom-to-operate, inventorship and ownership reviews with counsel.

## 6. Candidate claim areas for counsel — not claims

The following are investigation topics only. They are intentionally not written as patent claims because the technical embodiments are not yet complete:

- a specifically dimensioned shell-to-node transition that reduces a defined failure concentration;
- a specifically defined redundant interpenetrating SG3 arrangement that preserves a load path after a designated member failure;
- a manufacturing sequence that reproducibly forms the specified node/shell geometry at a stated feature scale and compensates for a quantified process shrinkage;
- a multi-functional mechanical/phononic lattice only after a physical operator and a measured wave-control effect are established.

No application should claim the abstract SG3 graph, an unmodified mathematical recursion or a performance result that has not been obtained.

## 7. Figures and supporting material

- [`../research/sg3_rigidity/sg3_level1_topology.svg`](../research/sg3_rigidity/sg3_level1_topology.svg) — level-1 tetrahedral graph topology.
- [`../research/sg3_rigidity/sg3_isostatic_rigidity.py`](../research/sg3_rigidity/sg3_isostatic_rigidity.py) — preliminary kinematic audit.
- [`../research/sg3_rigidity/sg3_rigidity_results.json`](../research/sg3_rigidity/sg3_rigidity_results.json) — finite-level numerical record.
- [`../research/SG3_NANOLATTICE_RESEARCH_NOTE.md`](../research/SG3_NANOLATTICE_RESEARCH_NOTE.md) — wider engineering research note.

The current figures do not disclose a completed shell or interpenetrating embodiment. New drawings will be required before a filing based on those variants.

## 8. Public disclosure and filing chronology

- 18 December 2025: public coordinate/connectivity data for the Sierpiński tetrahedral truss added to the authors' `Symmetric-Truss-Geometry-Data` repository.
- 8 September 2026: Sun–Khandelwal structural eigenmode classification/optimisation paper published online, using the same level-3 truss topology.
- 1 December 2026: SG3 graph construction disclosed in `RFT-SIRM/Evgeny-Theorem` (commit recorded in the prior-disclosure register).
- 2 December 2026: SG3 QPU graph implementation disclosed in `RFT-SIRM/RFT-QPU-Sierpinski`.
- 3 December 2026: SG3 trace-defect materials disclosed/updated in `RFT-SIRM/Evgeny-Theorem`.
- Initial E-SG3 public commit: to be added from the GitHub commit record after publication. This commit publishes the mechanical rigidity audit and this disclosure outline.
- No patent application number, official filing date or granted patent is currently recorded here.

A U.S. grace period must not be assumed to preserve foreign rights. USPTO guidance notes that a provisional application needs a written description satisfying 35 U.S.C. §112(a), and that an inventor's prior public disclosure may preclude patenting in foreign jurisdictions even where a limited U.S. exception applies. See the [USPTO provisional application guidance](https://www.uspto.gov/patents/basics/apply/provisional-application).

## 9. Inventorship, ownership and applicant

Before filing, identify every human who contributed to conception of each claimed technical feature. Establish employment/contractor/university obligations, written assignments, rights in drawings and data, and the proper applicant (individual or legal entity). Repository ownership and author attribution do not alone establish patent inventorship or chain of title.

## 10. Filing status

**NOT FILED.** This document is not submitted to a patent office, is not a provisional application, and must not be used to claim “patent pending”. Filing requires a complete, sufficiently detailed specification and drawings, correct inventors/applicant, forms, fees and applicable formalities. Qualified patent counsel should review and prepare any actual filing.
