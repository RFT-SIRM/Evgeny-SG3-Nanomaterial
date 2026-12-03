# E-SG3 graded-interface screening — preliminary study

**Status:** reproducible first-pass calculation, 3 December 2026\
**Model class:** one-dimensional, normal-incidence, linear, lossless longitudinal-wave transfer matrix\
**Evidence class:** analytical/numerical screening; no measured E-SG3 effective properties and no physical test

## 1. Question being screened

The proposed stack is a ceramic face layer, an SG3-derived graded transition, and a backing layer. The immediate, limited question is whether a *prescribed effective-impedance gradient* can reduce the normal-incidence reflection predicted by a one-dimensional linear-elastic model, relative to a direct ceramic/backing interface.

This is deliberately narrower than an impact-protection calculation. The model does not select a protective plate thickness, predict projectile defeat, or calculate hypervelocity impact, blast, shock damage, ceramic comminution, delamination, or fragment retention.

## 2. Material inputs and provenance

The screening inputs are summarized below. Impedance is calculated as

```math
Z = \rho c_L,
```

where \(\rho\) is density and \(c_L\) is longitudinal wave speed.

| Material | Density used | Longitudinal speed used | Acoustic impedance used | Data status |
|---|---:|---:|---:|---|
| Sintered B\(_4\)C | 2,500 kg/m³ | 14,500 m/s | 36.25 MRayl | Values reported in DEVCOM ARL-TR-9130, Table 1 |
| Sintered SiC | 3,180 kg/m³ | 12,000 m/s | 38.16 MRayl | Density and speed from ARL-TR-9130; impedance recomputed as \(\rho c_L\) |
| 6061-T6 aluminium | 2,700 kg/m³ | 6,430 m/s | 17.361 MRayl | Ambient measured values in the WSU ISP report |
| UHMWPE proxy, lower modulus | 935 kg/m³ | 1,989 m/s | 1.860 MRayl | Derived small-strain isotropic proxy, not measured wave speed |
| UHMWPE proxy, upper modulus | 935 kg/m³ | 2,813 m/s | 2.630 MRayl | Derived small-strain isotropic proxy, not measured wave speed |

For the UHMWPE screening interval, the literature's typical values \(\rho\approx0.93\text{--}0.94\,\mathrm{g/cm^3}\), \(\nu\approx0.46\), and tensile modulus \(E\approx0.8\text{--}1.6\,\mathrm{GPa}\) are inserted into the isotropic small-strain relation

```math
c_L = \sqrt{\frac{E(1-\nu)}{\rho(1+\nu)(1-2\nu)}}.
```

This is only a screening proxy. UHMWPE is viscoelastic and rate-dependent; a Dyneema/UHMWPE fibre laminate is also anisotropic and is **not** represented by this isotropic bulk-polymer proxy. Dynamic longitudinal wave speed and attenuation must be measured for the actual backing material and layup before design decisions.

### Source record

1. R. Brennan, M. Golt and M. Ivill, *Comparison of Dynamic Methods for Determining Elastic Property Measurements of Solid Materials*, DEVCOM Army Research Laboratory, ARL-TR-9130 (December 2020), Table 1. [Report PDF](https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9130.pdf).
2. W. Mamun, J. M. Winey and Y. M. Gupta, *Material Model for 6061-T6 Aluminum for Use in Wave Propagation Simulations*, Washington State University, Institute for Shock Physics internal report (November 2006), section A. [Report PDF](https://shock.wsu.edu/documents/2025/03/06-01-internal-report.pdf).
3. H. S. Vadivel, *Development of New Multiscale Polymer Composites for Water Lubricated Tribological Contacts*, Luleå University of Technology doctoral thesis (2021), Table 1.2. [Thesis PDF](https://www.diva-portal.org/smash/get/diva2%3A1543004/FULLTEXT01.pdf).
4. M. Shinde et al., “Towards an Ideal Energy Absorber: Relating Failure Mechanisms and Energy Absorption Metrics in Additively Manufactured AlSi10Mg Cellular Structures under Quasistatic Compression,” *Journal of Manufacturing and Materials Processing* 6(6), 140 (2022). [Article](https://doi.org/10.3390/jmmp6060140).
5. “An Analytical Study of a Periodic Multilayered Medium,” ACOUSTICS 2017, transfer-matrix formulation for layered acoustic media. [Proceedings PDF](https://www.acoustics.asn.au/conference_proceedings/AAS2017/papers/p45.pdf).

## 3. Model

At a single interface, the pressure-amplitude reflection coefficient at normal incidence is

```math
r = \frac{Z_2-Z_1}{Z_2+Z_1}, \qquad R_E=|r|^2.
```

For a homogeneous layer \(i\), the transfer matrix is

```math
\mathbf T_i =
\begin{bmatrix}
\cos(k_i h_i) & i Z_i\sin(k_i h_i)\\
i\sin(k_i h_i)/Z_i & \cos(k_i h_i)
\end{bmatrix},
\qquad k_i=\frac{2\pi f}{c_i}.
```

The multilayer matrix is the ordered product of the individual layer matrices. The output is the reflected and transmitted energy fractions for a wave incident from the ceramic half-space onto a semi-infinite backing.

The transition is currently a *synthetic target profile*: eight equal-thickness sublayers with logarithmic interpolation of impedance and wave speed between the two end media. Its total thickness is \(D\), left symbolic. Frequency is reported using the dimensionless variable

```math
q = \frac{fD}{c_{L,\mathrm{front}}}.
```

No physical thickness in millimetres is assumed. The profile is not computed from SG3 strut radii, shell thickness, relative density, or a homogenized stiffness tensor. In particular, a relative-density value alone does not determine impedance; both effective density and effective longitudinal modulus/speed are needed.

## 4. First-pass results

For the illustrative normalized frequency \(q=1\), this particular eight-step target profile gives:

| Front → backing | Direct-interface reflected energy | 8-step target-gradient reflected energy | Interpretation |
|---|---:|---:|---|
| B\(_4\)C → 6061-T6 | 12.41% | 0.244% | Lower reflection in this idealized 1D case |
| SiC → 6061-T6 | 14.03% | 0.047% | Lower reflection in this idealized 1D case |
| B\(_4\)C → UHMWPE proxy, \(E=0.8\) GPa | 81.43% | 2.259% | Strong mismatch; result depends on proxy assumptions |
| B\(_4\)C → UHMWPE proxy, \(E=1.6\) GPa | 74.77% | 17.10% | Strong sensitivity to the assumed polymer modulus |

These values are not performance predictions for a fabricated E-SG3 laminate. They are outputs of one chosen mathematical profile at one dimensionless frequency. At \(q\to0\), the finite transition tends to the direct-interface result. The plotted frequency response is oscillatory because the ideal model is lossless and includes layer interference.

**A reduction in reflected energy is not the same as energy absorption.** In this lossless model, energy not reflected is transmitted into the backing half-space. The model has no viscoelastic, plastic, frictional, damage or fracture dissipation mechanism. It cannot substantiate an SEA claim.

## 5. SEA: deliberately not assigned a predicted value

Specific energy absorption requires an actual stress–strain curve for the lattice or complete specimen, together with its measured bulk density and an explicit end strain \(\epsilon_D\):

```math
SEA = \frac{\int_0^{\epsilon_D}\sigma(\epsilon)\,d\epsilon}{\rho}.
```

The implementation accepts measured CSV data with columns `strain,stress_mpa` and requires the user to provide the measured specimen density and the selected densification strain. The repository includes `SEA_COMPRESSION_CURVE_TEMPLATE.csv`. It contains no fabricated demonstration curve. **SEA for E-SG3 is not computed**, because no physical E-SG3 specimen or measured compression curve exists.

## 6. Reproduction

From the repository root:

```bash
python -m pip install -r requirements.txt
python research/graded_interface/layered_impedance.py --out-dir research/graded_interface
python -m pytest -q
```

Optional SEA post-processing, only after a real compression CSV and measured specimen density exist:

```bash
python research/graded_interface/layered_impedance.py \
  --out-dir research/graded_interface \
  --sea-csv path/to/measured_compression_curve.csv \
  --density-kg-m3 MEASURED_BULK_DENSITY \
  --densification-strain MEASURED_OR_DECLARED_CUTOFF
```

## 7. What this study does not establish

- No effective elastic tensor, wave speed, attenuation or density has yet been homogenized from an actual finite-radius E-SG3 structure.
- No CAD model, node fillets, interface geometry, adhesive/bond law or manufacturing tolerance is represented.
- No shock equation of state, strain-rate-dependent constitutive model, contact, plasticity, ceramic damage, cohesive delamination or fragment dynamics is included.
- No ballistic, blast, micrometeoroid or spacecraft shielding performance is calculated.
- No claim of improved strength, toughness, impact resistance or SEA is made.

The phrase “graded E-SG3 interface” should therefore be read as a research hypothesis, not as a completed or qualified material.

## 8. Next evidence gates

1. Derive an actual shell/strut/node geometry from the SG3 graph and calculate its Boolean-union relative density.
2. Build and validate a representative-volume or finite-cell elastic model; extract directional effective density, stiffness and longitudinal/shear wave speeds with convergence checks.
3. Measure the real ceramic, transition, backing and bond-line wave speeds/attenuation at relevant temperature and frequency; use rate-dependent data if impact loading is the eventual use case.
4. Add a viscoelastic/damage-capable model with explicit interface failure; do not infer delamination resistance from impedance matching alone.
5. Obtain measured compression curves and specimen mass/volume before reporting SEA; compare candidates under matched density, geometry and loading protocol.

The first result is useful because it identifies a parameterized impedance path worth testing. It does not yet identify an optimal material stack.
