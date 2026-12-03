# E-SG3-T: rigid-jointed Euler–Bernoulli frame screening

**Evidence class:** reduced-order numerical model. This is not solid/shell FEM, a measured E-SG3 specimen, or a strength / buckling / fracture prediction.

## Why this model was added

The preceding central-force truss model carried axial force only. This follow-on model assigns each SG3 edge a circular Euler–Bernoulli beam with axial extension, bending in two planes, and Saint-Venant torsion. Beam ends share all six translational and rotational degrees of freedom at each graph vertex (rigid-joint assumption). The four outer tetrahedron vertices are prescribed with symmetric affine infinitesimal strain; the other translations and rotations are statically condensed.

## Reference parameters

- SG3 levels: 1, 2 and 3.
- Member radius / member length: `alpha = 0.05`, hence diameter / length = 0.10.
- Parent isotropic material: `E = 1` for normalization; Poisson ratio `nu = 0.20`.
- Circular section: `A = pi*r^2`, `I_y = I_z = pi*r^4/4`, `J = pi*r^4/2`.
- The spherical node caps in the CAD model are **not separately meshed** in this frame stiffness calculation. Rigid joints approximate rotational continuity but do not capture node stress concentrations or finite node compliance.

## Normalized stiffness results

| Level | Vertices / members | `E_x/E` | `E_y/E` | `E_z/E` | Condition number |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 / 24 | 0.0170191 | 0.0170191 | 0.0203764 | 7.80995 |
| 2 | 34 / 96 | 0.00427174 | 0.00427174 | 0.00511291 | 7.85454 |
| 3 | 130 / 384 | 0.00107012 | 0.00107012 | 0.00128202 | 7.90239 |

One refinement step reduces normalized normal stiffness by approximately 3.98–3.99 times in this rigid-jointed frame model. The trend is close to, but not exactly, the factor-four result from the axial-only model because bending and torsion contribute additional stiffness.

Compared with the axial-only central-force result, the rigid-jointed frame model is about 1.9–2.8% stiffer in the reported directions for the chosen radius ratio. This modest increase is expected for slender beams where axial deformation dominates.

## Sensitivity

Changing the parent Poisson ratio from 0.20 to 0.35 changes the level-2 `E_x/E` by about 0.005% in this model. Changing `alpha` from 0.04 to 0.06 has a much larger effect, as expected from the area and second-moment dependence on radius. Full values are in `beam_frame_results.json`.

This is a model-parameter sweep, not a tolerance or manufacturing study.

## A material-property scenario, not a material claim

Jiang et al. (*Science Advances* 11, eadw6632, 2025; DOI `10.1126/sciadv.adw6632`) report a high-entropy ceramic nanolattice process with features down to about 150 nm. Their paper gives a calculated HEC density of 4.95 g/cm³ (average of 4.88 and 5.03 g/cm³ by two methods) and uses `E = 300 GPa`, `nu = 0.20` in its own finite-element material model.

Those values are used here only as a hypothetical parent-material input scenario. They do not establish that E-SG3 can be fabricated in that HEC or that the same constitutive response transfers to SG3.

| Level | CAD relative density | Scenario effective density (g/cm³) | Scenario `E_x = E_y` (GPa) | Scenario `E_z` (GPa) |
|---:|---:|---:|---:|---:|
| 1 | 6.232% | 0.30851 | 5.1057 | 6.1129 |
| 2 | 4.394% | 0.21753 | 1.2815 | 1.5339 |
| 3 | 2.738% | 0.13555 | 0.3210 | 0.3846 |

These effective moduli are obtained by multiplying the frame `E_eff/E_parent` ratios by 300 GPa. The effective densities use the separate finite-radius CAD union densities multiplied by 4.95 g/cm³. Because node-cap mass is included in the CAD volume but not explicitly meshed in the frame stiffness, the resulting specific-stiffness comparison is indicative only. No experimental E-SG3 property is implied.

## Exclusions and next physical model

This model omits Timoshenko shear deformation, explicit spherical node solids, node stress concentrations, local shell reinforcement, geometric nonlinearity, member buckling, initial imperfections, contact, plasticity, damage and fracture. It also treats a finite tetrahedron with corner-imposed affine strain, not a periodic bulk material.

The next validation model should use 3D solid elements for nodes and member junctions (or a beam-to-solid submodel), a measured material constitutive law, mesh convergence, linear buckling and geometrically nonlinear post-buckling analysis, and a matched-relative-density benchmark against established octet and Diamond/I-WP structures.

## Reproduction

From the repository root:

```bash
python -m pytest -q research/sg3_geometry/tests
python research/sg3_geometry/beam_frame_screen.py \
  --levels 1 2 3 --alpha 0.05 --poisson-ratio 0.20 \
  --output research/sg3_geometry/beam_frame_results.json
```

The solver uses NumPy and the existing `sg3_finite_radius.py` module. It does not require CadQuery.


## Matched-relative-density comparison point

The companion CAD density screen reaches 19.9604% at level 1 (`alpha=0.09450`) and 20.0043% at level 2 (`alpha=0.11493`). These are close to the 20% relative-density octet design used in the cited HEC study, so they offer candidate E-SG3 geometries for a future matched-volume-fraction topology comparison. No 20% level-3 CAD result is claimed.

With the paper's parent-material FE inputs treated strictly as a scenario (`E=300 GPa`, `nu=0.20`), the beam model gives `E_x=E_y=19.17 GPa` at level 1 and `7.43 GPa` at level 2. The spherical CAD node caps contribute to the matched CAD density but are not meshed in the beam stiffness model; therefore these values are screening estimates only.
