# Validation roadmap

This roadmap defines evidence gates. It does not claim that any gate has passed.

## Gate 0 — research and rights baseline

- [x] Identify the public SG3 graph and related mathematical/QPU source repositories.
- [x] Compare the level-3 recursive graph against the earlier public Sierpiński tetrahedral truss dataset: all 130 nodes and 384 undirected edges match after coordinate alignment, scaling and node relabelling; record the base graph as prior art.
- [x] Record the current evidence boundary and known prior public disclosures.
- [x] Establish BUSL-1.1 parameters and a separate patent-rights notice.
- [ ] Complete inventorship, ownership and chain-of-title review with counsel.
- [ ] Decide which technical details can be disclosed after the review.

## Gate 1 — geometry and CAD

- [x] Generate finite-radius E-SG3-T reference geometry for levels 1–3; calculate Boolean-union relative density and verify STEP/STL round trips for the stated reference geometry.
- [x] Calculate graph clearances and run separate axial-truss and rigid-jointed beam-frame stiffness screens for the stated finite-cell boundary conditions.
- [x] Generate CAD relative-density-matched variants near 20% for levels 1 and 2; level 3 remains unmatched.
- [ ] Extend the exact 20% relative-density CAD match to level 3 and add manufacturing-tolerance sensitivity.

- [ ] Export a watertight CAD representation of each approved candidate geometry.
- [ ] Define member radii, node fillets, shell thicknesses, clearances and minimum feature size.
- [ ] Verify self-intersection, local thickness, manufacturability and geometric convergence.
- [ ] Compute relative density using the Boolean-union volume, not a sum that double-counts overlaps.

## Gate 2 — mechanical models

- [x] Implement a first-pass 1D normal-incidence linear-acoustic transfer-matrix screen for a parameterized graded impedance profile.
- [ ] Homogenize directional effective density, stiffness, wave speed and attenuation from an actual finite-radius E-SG3 geometry.
- [ ] Replace the small-strain UHMWPE proxy with measured dynamic properties for the selected backing grade and layup.

- [ ] Independently validate element types and boundary conditions against analytical/simple reference structures; existing beam-frame regression tests are implementation checks, not independent validation.
- [ ] Run mesh-convergence checks for linear elasticity using a solid/shell continuum model; the existing Euler–Bernoulli beam-frame screen is reduced-order and does not satisfy this gate.
- [ ] Include geometric nonlinearity, imperfections and local buckling.
- [ ] Add a calibrated material constitutive law and a fracture/damage model.
- [ ] Quantify sensitivity to member diameter, node geometry and material scatter.

## Gate 3 — matched-density comparison

Compare approved E-SG3 candidates against octet-truss and Diamond/I-WP benchmarks at matched relative density, outer dimensions, feature scale and test conditions.

Required outputs include effective modulus, peak strength, specific strength, plateau stress, energy absorption, deformation at first damage, residual load capacity after controlled damage and fracture energy. Report uncertainty intervals and boundary-condition sensitivity.

## Gate 4 — manufacturing and specimen validation

- [ ] Select a fabrication route and define its minimum feature size.
- [ ] Measure shrinkage, defects, node radii and actual strut/shell thickness.
- [ ] Image specimens before and after loading.
- [ ] Conduct compression, tension, shear, bending and cyclic tests as appropriate.
- [ ] Compare measured geometry and response against the validated numerical model.

## Gate 5 — claims and release

- [ ] Use “high-strength”, “tough”, “damage tolerant” or similar performance language only after matched-protocol measurements.
- [ ] Keep mathematical results, numerical simulations, proposed engineering and experiments in separate evidence categories.
- [ ] Obtain patent-counsel approval before publishing enabling technical details or commercial claims.
