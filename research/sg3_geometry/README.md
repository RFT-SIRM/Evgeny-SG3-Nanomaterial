# E-SG3-T finite-radius geometry and axial-truss screening

**Status:** parameterised reference geometry and reduced-order topology screening; not a qualified material, periodic homogenisation, continuum FEM or experiment.

## Model definition

The recursive SG3 graph and barycentric embedding follow the public `RFT-SIRM/RFT-QPU-Sierpinski` implementation. The reference solid uses a regular tetrahedron of edge length `L`, circular cylindrical members with radius `r = alpha * L / 2^m`, spherical node caps of the same radius, Boolean union of all primitives, and clipping to the parent tetrahedron. The reported CAD relative density is the union volume divided by the parent tetrahedron volume for exactly this chosen geometry. It is not the previous cylinder-sum approximation and it is not universal for other node, shell, fillet or coating designs.

Reference parameter: `alpha = 0.05` (diameter/member-length = 0.10), `L = 1 mm` for the reference STEP/STL and geometric scale only. The same CAD solids were uniformly scaled for the 150 nm feature scenario.

## Geometry results

| Level | Vertices | Members | CAD relative density | Union volume (mm^3) | Surface area (mm^2) |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 24 | 6.2324458% | 0.00734500780 | 1.10149448 |
| 2 | 34 | 96 | 4.3944510% | 0.00517891019 | 1.26725557 |
| 3 | 130 | 384 | 2.7383725% | 0.00322720293 | 1.38003742 |

The older first-order beam estimate in the initial audit added untrimmed cylinder volumes and deliberately omitted node volumes and member overlap. It is an asymptotic screening estimate, not the CAD union density. The lower values above come from the explicit CAD union and outer-boundary clip.

## Clearance

At `alpha=0.05`, the minimum nonincident edge-axis gap is `0.70710678` times the member length. The capsule-contact threshold derived from the closest nonincident axes is `alpha = 0.35355339`; the chosen `alpha=0.05` is 14.14% of that threshold. This geometric clearance calculation does not account for fabrication errors, sintering distortion, surface roughness or coatings.

## Axial-truss stiffness screen

A separate central-force model assigns each member axial stiffness `k_e = E A_e/l_e`, with circular area `A_e = pi (alpha*l_e)^2`. Four outer corner vertices receive an affine small-strain displacement; all remaining graph DOFs are statically condensed. The reported matrix `C/E` is a dimensionless stiffness matrix for this finite tetrahedral element.

| Level | E_x/E | E_y/E | E_z/E | Stiffness matrix condition number |
|---:|---:|---:|---:|---:|
| 1 | 0.01666081 | 0.01666081 | 0.01999297 | 8 |
| 2 | 0.00416520 | 0.00416520 | 0.00499824 | 8 |
| 3 | 0.00104130 | 0.00104130 | 0.00124956 | 8 |

Within this model, every one-level refinement reduces the corner-condensed normal stiffness ratios by exactly a factor of four. This is a topology-level result for the stated bar model, not the elastic modulus of a fabricated SG3 material. It omits member bending, torsion, node rotational stiffness, shell effects, contact, buckling, imperfections, damage and fracture. It is not periodic bulk homogenisation.

## 150 nm feature-size scenario

Jiang et al., *Science Advances* 11, eadw6632 (2025), report a high-entropy ceramic nanolattice fabrication route with a minimum feature size around 150 nm and bulk HEC density 4.95 g/cm^3. This is used only as a scale and density scenario. Their architecture, process and mechanical performance are not transferred to E-SG3.

For `alpha=0.05`, setting the member diameter to 150 nm gives:
- member length = 1.5 um at all levels;
- outer tetrahedron edge = 3 um (level 1), 6 um (level 2), 12 um (level 3);
- modelled E-SG3-T mass per tetrahedron at 4.95 g/cm^3 = 0.9817 pg, 5.5373 pg and 27.6042 pg respectively.

The mass figures are arithmetic estimates from the CAD relative density and the literature density assumption, not measured specimen masses.

## CAD verification

For each reference CAD solid:
1. OpenCascade B-rep validity was true and exactly one solid was present.
2. STEP was re-imported; relative volume differences were below `6.8e-5`.
3. STL meshes were watertight; independent mesh-volume differences were below `4.3e-5`.

The specific stepwise values are preserved in `results.json`. CAD generation requires optional CadQuery and trimesh dependencies; the graph and axial-truss calculations use NumPy. The test suite intentionally does not require the optional CAD dependencies.

## Reproduction

```bash
python -m pip install -r requirements-cad.txt
python sg3_finite_radius.py --out-dir generated
python -m pytest -q tests
```

Outputs are JSON, SVG, STEP and STL files in `generated/`.

## Evidence boundary and next model

This package does not claim strength, toughness, fatigue life, ballistic/shock performance or manufacturability. The next higher-fidelity step is a solid/beam FEM model with measured parent-material constitutive data, node geometry, imperfections, periodic or clearly specified finite-element boundary conditions, mesh convergence and calibrated buckling/damage criteria. A separate matched-relative-density benchmark against octet and Diamond/I-WP cells is needed before any performance comparison.


## Matched-density CAD screening

The cited ceramic-nanolattice study used a 20% relative-density design for its octet comparison. Exact CAD union calculations were therefore run at levels 1 and 2 with increased member radii to reach the same volume fraction. The Boolean solids remained valid and connected.

| Level | alpha = r/l | d/l | CAD relative density | Fraction of geometric contact limit |
|---:|---:|---:|---:|---:|
| 1 | 0.09450 | 0.18900 | 19.9604% | 26.73% |
| 2 | 0.11493 | 0.22986 | 20.0043% | 32.51% |

These two points provide volume-fraction-matched E-SG3 geometries for a later topology benchmark. They do not establish matched mechanical performance. The exact level-3 high-radius Boolean union was not completed; no level-3 20% density value is reported.

For a purely dimensional 150 nm member-diameter scenario, these matched-density geometries correspond to member lengths of 0.794 μm (level 1) and 0.653 μm (level 2), with outer tetrahedron edges of 1.587 μm and 2.610 μm. This maps a literature feature-size scale onto the E-SG3 model; it is not a fabrication demonstration.

The companion beam-frame screen, using the published paper's `E = 300 GPa`, `nu = 0.20` only as a hypothetical parent-material input, produces directional `E_x = E_y` scenarios of 19.17 GPa (level 1) and 7.43 GPa (level 2). The results are not measured and omit explicit node-solid compliance and stress concentrations. Full values are in `density_match_screening.json`.
