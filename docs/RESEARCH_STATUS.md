# Research status

**Status date:** 4 December 2026\
**Project stage:** graph-rigidity audit, finite-radius reference CAD and reduced-order screening; no physical demonstrator

## Objective

Investigate an SG3-derived tetrahedral architecture as a candidate platform for architected ceramic or carbon materials. The first scientific gate is a reproducible comparison against established lattice geometries at matched relative density, characteristic feature size and loading protocol.

## Results now included in this repository

- Exact recursive SG3 graph construction and ideal coordinates are referenced from the linked RFT-SIRM baseline.
- A central-force rigidity matrix has numerical rank \(3V-6\) for levels 1–3.
- An exact SymPy body-joint constraint matrix for four rigid tetrahedral subframeworks has rank 18 and a nonzero 18-by-18 minor.
- Removing one level-1 bar adds one internal infinitesimal mechanism.
- A first-order beam-volume estimate is recorded with explicit assumptions and omissions.
- A separate rigid-jointed Euler–Bernoulli beam-frame finite-element screen is available for levels 1–3 under stated finite-cell boundary conditions.
- The public level-3 Sierpiński tetrahedral truss data have been compared against the recursive SG3 graph: all 130 nodes and all 384 undirected edges match after rigid alignment, uniform scaling and node relabelling.

The graph-rigidity SVD and body-joint calculation are graph-theoretic/kinematic evidence. The all-level body-joint induction argument is not yet Lean-formalized or independently reviewed. The beam-frame output is a reduced-order beam-element model, not mesh-converged solid/shell continuum FEM or periodic homogenization. The first-order density estimate excludes node volumes, fillets, shell surfaces and member overlaps; for the stated finite-radius reference solids, use the separately recorded Boolean-union CAD densities instead.

## Additional graded-interface screening (3 December 2026)

A reproducible 1D normal-incidence, lossless, linear-acoustic transfer-matrix screen now compares abrupt ceramic/backing interfaces with a hypothetical eight-step logarithmic impedance bridge. The model uses published B4C, SiC and 6061-T6 reference inputs, plus a clearly labelled small-strain UHMWPE proxy interval. It reports reflected and transmitted wave energy only. The bridge is not homogenized from the SG3 graph, and lower reflection is not energy absorption.

A separate SEA routine is available for later measured compression curves. **SEA remains uncomputed** because no E-SG3 specimen stress-strain curve or measured bulk density exists. The model is not a ballistic, shock, fracture or delamination simulation.

## Evidence not yet established

- Manufacturing-ready CAD with verified filleted node transitions, shell variants, process tolerances and shrinkage compensation. Finite-radius cylindrical-member/spherical-node reference CAD already exists for levels 1–3, but it is not yet a manufacturing-qualified design.
- Mesh-converged linear and nonlinear finite-element analysis.
- A validated constitutive and fracture model for a selected material.
- A matched-density benchmark against octet, Diamond or I-WP architectures.
- A fabricated E-SG3 sample or measured stress-strain data.
- Any patent filing or grant specific to E-SG3.

## Design variants

E-SG3-T, E-SG3-S and E-SG3-I are research directions. The shell and interpenetrating variants have not yet been reduced to dimensioned CAD or a validated fabrication process. No property or superiority claim is made for them.

## Publication boundary

This public repository includes the preliminary research note, rigidity script, numerical results, topology drawing, finite-radius reference CAD and beam-frame screening, graded-interface screen, and preliminary patent disclosure. Additional rigidity and prior-art comparison scripts and tests are included in the research directories. The exact level-3 graph comparison and external-source chronology are recorded in [PRIOR_ART_GRAPH_COMPARISON.md](PRIOR_ART_GRAPH_COMPARISON.md) and [PRIOR_PUBLIC_DISCLOSURES.md](PRIOR_PUBLIC_DISCLOSURES.md). The patent disclosure is not a patent application and does not establish a filing date.

## Finite-radius geometry and mechanical screening (3 December 2026)

A parameterised E-SG3-T reference solid was constructed for levels 1–3 from cylindrical members and spherical node caps, Boolean-unioned and clipped to the outer regular tetrahedron. With radius/member-length ratio alpha = 0.05, the CAD union relative densities are 6.232%, 4.394% and 2.738%. STEP round-trip and watertight STL mesh checks passed for the exported reference solids.

Two independent reduced-order stiffness models are recorded: (1) a pin-jointed central-force axial-bar model and (2) a rigid-jointed Euler–Bernoulli frame model with axial extension, bending and torsion. Both use affine small-strain displacements at the four outer corners and static condensation of internal degrees of freedom. They are finite-cell model outputs, not periodic homogenization or measured material properties. The frame model omits explicit node solids and stress concentrations. Exact CAD density-matched variants near 20% were also calculated for levels 1 and 2; level 3 remains unmatched.

A 150 nm feature-size scenario is included only as a scale reference to published ceramic nanolattice work. It does not establish E-SG3 manufacturability or transfer another material's constitutive properties. Strength, toughness, buckling, damage and fracture remain unestablished. The level-1 and level-2 20% geometry variants support a future matched-volume-fraction comparison; no such level-3 geometry is claimed.


## Prior-art geometry comparison (4 December 2026)

The public `SierpińskiTetrahedralTruss_Data.mat` dataset in Shiyao Sun's `Symmetric-Truss-Geometry-Data` repository was added on 18 December 2025. Its `coord` and `conn` arrays were compared with our recursively generated SG3 level-3 geometry. All 130 nodes match after rigid alignment and uniform scaling (maximum residual 6.6631e-12 cm in the source coordinate units), and all 384 undirected edges match exactly. The independent central-force rigidity matrix rebuilt from those source arrays has numerical rank 384 and right nullity 6. The base level-3 graph and its conventional structural-vibration use are prior art; this does not establish that the external work contains the separate SU(2) graph-connection trace identities in Evgeny-Theorem. Full method and limitations are in [PRIOR_ART_GRAPH_COMPARISON.md](PRIOR_ART_GRAPH_COMPARISON.md).
