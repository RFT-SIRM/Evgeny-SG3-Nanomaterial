#!/usr/bin/env python3
"""First-pass 1D linear-acoustic screening of graded E-SG3 interfaces.

This is an impedance/reflection model for normally incident, small-amplitude,
linear longitudinal waves in lossless isotropic layers. It is NOT a ballistic,
shock, fracture, delamination, finite-element, or material qualification model.

The SG3 transition is represented only by a user-defined effective-impedance
profile. No effective properties are inferred from SG3 topology in this file.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import numpy as np


@dataclass(frozen=True)
class Material:
    name: str
    density_kg_m3: float
    longitudinal_speed_m_s: float
    basis: str
    source: str
    caveat: str = ""

    @property
    def impedance_pa_s_m(self) -> float:
        return self.density_kg_m3 * self.longitudinal_speed_m_s

    @property
    def impedance_mrayl(self) -> float:
        return self.impedance_pa_s_m / 1.0e6


def longitudinal_speed_isotropic(E_pa: float, poisson: float, density_kg_m3: float) -> float:
    """Small-strain isotropic longitudinal speed from E, nu and density."""
    if E_pa <= 0 or density_kg_m3 <= 0:
        raise ValueError("E and density must be positive")
    if not (-1.0 < poisson < 0.5):
        raise ValueError("Poisson ratio must be between -1 and 0.5")
    factor = (1.0 - poisson) / ((1.0 + poisson) * (1.0 - 2.0 * poisson))
    return math.sqrt(E_pa * factor / density_kg_m3)


def reflection_coefficient(z_left: float, z_right: float) -> float:
    """Pressure-amplitude reflection coefficient at one normal-incidence interface."""
    if z_left <= 0 or z_right <= 0:
        raise ValueError("Acoustic impedances must be positive")
    return (z_right - z_left) / (z_right + z_left)


def layer_matrix(z: float, c: float, thickness_fraction: float,
                 normalized_frequency: float, c_ref: float) -> np.ndarray:
    """Transfer matrix for one lossless layer using state [pressure, velocity].

    normalized_frequency is q = f*D/c_ref, where D is total graded-layer
    thickness; thickness_fraction is h_i/D.
    """
    if min(z, c, c_ref) <= 0 or thickness_fraction < 0:
        raise ValueError("Layer properties must be positive and thickness non-negative")
    phase = 2.0 * math.pi * normalized_frequency * thickness_fraction * c_ref / c
    cosine = math.cos(phase)
    sine = math.sin(phase)
    return np.array(
        [[cosine, 1j * z * sine], [1j * sine / z, cosine]],
        dtype=np.complex128,
    )


def stack_coefficients(front: Material, backing: Material,
                       layers: Iterable[tuple[float, float, float]],
                       normalized_frequency: float) -> dict[str, float]:
    """Return pressure reflection and energy reflection/transmission.

    Each layer tuple is (Z [Pa s/m], c [m/s], h/D). With real, lossless
    properties the reflected plus transmitted energy should equal one.
    """
    M = np.eye(2, dtype=np.complex128)
    for z, c, hfrac in layers:
        M = M @ layer_matrix(z, c, hfrac, normalized_frequency,
                             front.longitudinal_speed_m_s)

    z0 = front.impedance_pa_s_m
    zl = backing.impedance_pa_s_m
    A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    denom = A + B / zl + z0 * (C + D / zl)
    if abs(denom) == 0:
        raise ArithmeticError("Singular transfer-matrix denominator")
    t_pressure = 2.0 / denom
    r_pressure = (A + B / zl) * t_pressure - 1.0
    r_energy = float(abs(r_pressure) ** 2)
    t_energy = float((z0 / zl) * abs(t_pressure) ** 2)
    return {
        "r_pressure_real": float(r_pressure.real),
        "r_pressure_imag": float(r_pressure.imag),
        "reflection_energy_fraction": r_energy,
        "transmission_energy_fraction": t_energy,
        "energy_balance_error": abs(r_energy + t_energy - 1.0),
    }


def log_gradient(front: Material, backing: Material, n_layers: int = 8
                 ) -> list[tuple[float, float, float]]:
    """Build a synthetic log-linear impedance and speed bridge.

    This is a target-profile parameterization only, not an SG3 homogenization.
    The total graded thickness is D; each layer is D/n_layers.
    """
    if n_layers < 1:
        raise ValueError("n_layers must be >= 1")
    z0, z1 = front.impedance_pa_s_m, backing.impedance_pa_s_m
    c0, c1 = front.longitudinal_speed_m_s, backing.longitudinal_speed_m_s
    layers = []
    for i in range(1, n_layers + 1):
        t = i / (n_layers + 1)
        z = math.exp((1.0 - t) * math.log(z0) + t * math.log(z1))
        c = math.exp((1.0 - t) * math.log(c0) + t * math.log(c1))
        layers.append((z, c, 1.0 / n_layers))
    return layers


def analyze_pair(front: Material, backing: Material, n_layers: int = 8,
                 q_max: float = 2.0, samples: int = 401) -> dict:
    """Compare abrupt interface and a synthetic graded bridge."""
    q_values = np.linspace(0.0, q_max, samples)
    graded = log_gradient(front, backing, n_layers)
    q_rows = []
    max_balance_error = 0.0
    for q in q_values:
        abrupt = stack_coefficients(front, backing, [], float(q))
        bridge = stack_coefficients(front, backing, graded, float(q))
        max_balance_error = max(max_balance_error,
                                abrupt["energy_balance_error"],
                                bridge["energy_balance_error"])
        q_rows.append({
            "q_fD_over_c_front": float(q),
            "abrupt_reflection_energy_fraction": abrupt["reflection_energy_fraction"],
            "graded_reflection_energy_fraction": bridge["reflection_energy_fraction"],
            "graded_transmission_energy_fraction": bridge["transmission_energy_fraction"],
        })

    at_q1 = min(q_rows, key=lambda row: abs(row["q_fD_over_c_front"] - 1.0))
    q_band = [r for r in q_rows if 0.25 <= r["q_fD_over_c_front"] <= q_max]
    band_mean = (float(np.mean([r["graded_reflection_energy_fraction"] for r in q_band]))
                 if q_band else None)
    return {
        "front": asdict(front) | {"impedance_MRayl": front.impedance_mrayl},
        "backing": asdict(backing) | {"impedance_MRayl": backing.impedance_mrayl},
        "gradient": {
            "kind": "synthetic logarithmic impedance/speed bridge",
            "n_layers": n_layers,
            "thickness": "dimensionless total thickness D; equal sublayer thickness D/N",
            "effective_properties_measured": False,
        },
        "abrupt_interface_reflection_energy_fraction": q_rows[0]["abrupt_reflection_energy_fraction"],
        "at_q_equals_1": at_q1,
        "graded_band_mean_reflection_energy_fraction_q_0p25_to_qmax": band_mean,
        "q_sweep": q_rows,
        "max_lossless_energy_balance_error": max_balance_error,
    }


def sea_from_stress_strain(strain: Iterable[float], stress_mpa: Iterable[float],
                           density_kg_m3: float, densification_strain: float) -> dict:
    """Calculate quasi-static SEA from measured engineering stress-strain data.

    SEA [J/g] = integral_0^epsD stress[MPa] d(strain) / density[g/cm^3].
    This function does not turn acoustic transmission into absorbed energy.
    """
    eps = np.asarray(list(strain), dtype=float)
    sig = np.asarray(list(stress_mpa), dtype=float)
    if eps.size < 2 or eps.shape != sig.shape:
        raise ValueError("At least two paired strain/stress data points are required")
    if density_kg_m3 <= 0:
        raise ValueError("density_kg_m3 must be positive")
    if not (eps[0] <= 0.0 and np.all(np.diff(eps) > 0.0)):
        raise ValueError("strain must be strictly increasing and begin at or below zero")
    if np.any(sig < 0.0) or not np.all(np.isfinite(sig)):
        raise ValueError("stress must be finite and non-negative")
    if not (eps[0] <= densification_strain <= eps[-1]):
        raise ValueError("densification_strain must lie within the measured strain range")

    mask = eps < densification_strain
    eps_use = eps[mask]
    sig_use = sig[mask]
    if eps_use.size == 0 or eps_use[-1] != densification_strain:
        s_at_end = float(np.interp(densification_strain, eps, sig))
        eps_use = np.append(eps_use, densification_strain)
        sig_use = np.append(sig_use, s_at_end)
    if eps_use[0] < 0:
        sig0 = float(np.interp(0.0, eps_use, sig_use))
        eps_use = np.insert(eps_use, 0, 0.0)
        sig_use = np.insert(sig_use, 0, sig0)
    area_mpa = float(np.sum(0.5 * (sig_use[1:] + sig_use[:-1]) * np.diff(eps_use)))
    density_g_cm3 = density_kg_m3 / 1000.0
    return {
        "densification_strain": densification_strain,
        "volumetric_energy_absorption_MJ_m3": area_mpa,
        "sea_J_g": area_mpa / density_g_cm3,
        "density_kg_m3": density_kg_m3,
        "method": "quasi-static measured stress-strain integration; not predicted by impedance model",
    }


def _write_svg_plot(results: dict, path: Path) -> None:
    """Create a compact SVG plot for the two primary screening pairs."""
    width, height = 1040, 650
    left, right, top, bottom = 100, 30, 58, 150
    pw, ph = width - left - right, height - top - bottom
    # Plot B4C/Al and B4C/UHMWPE (lower-modulus proxy); the full comparison
    # table also retains SiC/Al and the upper UHMWPE proxy case.
    selected = [results["comparisons"][0], results["comparisons"][2]]
    xs = [r["q_fD_over_c_front"] for r in selected[0]["q_sweep"]]
    series = []
    labels = [
        "B4C to 6061-T6 — abrupt",
        "B4C to 6061-T6 — 8-layer target",
        "B4C to UHMWPE proxy (E=0.8 GPa) — abrupt",
        "B4C to UHMWPE proxy (E=0.8 GPa) — 8-layer target",
    ]
    for comp in selected:
        sweep = comp["q_sweep"]
        series.append([r["abrupt_reflection_energy_fraction"] for r in sweep])
        series.append([r["graded_reflection_energy_fraction"] for r in sweep])
    palette = ["#263b73", "#247c68", "#a64b37", "#8c6bb1"]

    def X(x): return left + (x / max(xs)) * pw
    def Y(y): return top + (1.0 - y) * ph

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="100" y="30" font-family="Arial" font-size="22" font-weight="bold" fill="#1c2634">1D normal-incidence reflected energy — screening model</text>',
    ]
    for tick in np.linspace(0, 1, 6):
        y = Y(float(tick))
        parts.append(f'<line x1="{left}" y1="{y:.2f}" x2="{width-right}" y2="{y:.2f}" stroke="#d9dee6" stroke-width="1"/>')
        parts.append(f'<text x="{left-14}" y="{y+5:.2f}" text-anchor="end" font-family="Arial" font-size="14" fill="#344054">{tick:.1f}</text>')
    for tick in np.linspace(0, max(xs), 5):
        x = X(float(tick))
        parts.append(f'<line x1="{x:.2f}" y1="{top}" x2="{x:.2f}" y2="{height-bottom}" stroke="#edf0f4" stroke-width="1"/>')
        parts.append(f'<text x="{x:.2f}" y="{height-bottom+25}" text-anchor="middle" font-family="Arial" font-size="14" fill="#344054">{tick:.2f}</text>')
    parts.extend([
        f'<line x1="{left}" y1="{top}" x2="{left}" y2="{height-bottom}" stroke="#344054" stroke-width="2"/>',
        f'<line x1="{left}" y1="{height-bottom}" x2="{width-right}" y2="{height-bottom}" stroke="#344054" stroke-width="2"/>',
        f'<text x="{left+pw/2}" y="{height-bottom+55}" text-anchor="middle" font-family="Arial" font-size="16" fill="#1c2634">Normalized frequency q = f D / c_front</text>',
        f'<text transform="translate(28 {top+ph/2}) rotate(-90)" text-anchor="middle" font-family="Arial" font-size="16" fill="#1c2634">Reflected energy fraction |r|²</text>',
    ])
    for idx, (label, ys) in enumerate(zip(labels, series)):
        color = palette[idx]
        dash = ' stroke-dasharray="8 5"' if "abrupt" in label else ""
        coords = " ".join(f'{X(x):.2f},{Y(y):.2f}' for x, y in zip(xs, ys))
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.8"{dash}/>')
    legend_y = height - 64
    for idx, label in enumerate(labels):
        color = palette[idx]
        col = idx % 2
        row = idx // 2
        x = left + col * 470
        y = legend_y + row * 24
        dash = ' stroke-dasharray="8 5"' if "abrupt" in label else ""
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x+34}" y2="{y}" stroke="{color}" stroke-width="3"{dash}/>')
        parts.append(f'<text x="{x+44}" y="{y+5}" font-family="Arial" font-size="13" fill="#344054">{label}</text>')
    parts.append(f'<text x="{left}" y="{height-8}" font-family="Arial" font-size="11" fill="#667085">Lossless linear model. Gradient is hypothetical; UHMWPE is a small-strain isotropic proxy, not measured dynamic data.</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def _write_svg_stack(path: Path) -> None:
    """Create a not-to-scale conceptual layer diagram."""
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="430" viewBox="0 0 1200 430">
<rect width="1200" height="430" fill="#ffffff"/>
<text x="600" y="42" text-anchor="middle" font-family="Arial" font-size="25" font-weight="bold" fill="#1c2634">E-SG3 graded-interface concept — not to scale</text>
<text x="600" y="72" text-anchor="middle" font-family="Arial" font-size="14" fill="#667085">Conceptual stack for model definition; no qualified geometry, thickness or material specification</text>
<text x="192" y="112" text-anchor="middle" font-family="Arial" font-size="15" font-weight="bold" fill="#9a3412">Incident longitudinal wave</text>
<text x="927" y="112" text-anchor="middle" font-family="Arial" font-size="15" font-weight="bold" fill="#166534">Transmitted wave into backing</text>
<g transform="translate(70,125)">
<rect x="0" y="0" width="245" height="150" rx="8" fill="#b9c8d9" stroke="#334155" stroke-width="2"/>
<text x="122" y="55" text-anchor="middle" font-family="Arial" font-size="21" font-weight="bold" fill="#182433">Ceramic face</text>
<text x="122" y="84" text-anchor="middle" font-family="Arial" font-size="16" fill="#182433">B₄C / SiC</text>
<text x="122" y="115" text-anchor="middle" font-family="Arial" font-size="13" fill="#344054">Input half-space in model</text>
<g transform="translate(285,0)">
<rect x="0" y="0" width="400" height="150" rx="8" fill="#f7f8fa" stroke="#334155" stroke-width="2"/>
<rect x="1" y="1" width="50" height="148" fill="#b4c9d9"/>
<rect x="51" y="1" width="50" height="148" fill="#c4d4d9"/>
<rect x="101" y="1" width="50" height="148" fill="#d2ded2"/>
<rect x="151" y="1" width="50" height="148" fill="#dce1c5"/>
<rect x="201" y="1" width="50" height="148" fill="#e9dfb8"/>
<rect x="251" y="1" width="50" height="148" fill="#ead0aa"/>
<rect x="301" y="1" width="49" height="148" fill="#e9bd9e"/>
<rect x="350" y="1" width="49" height="148" fill="#e6a993"/>
<text x="200" y="55" text-anchor="middle" font-family="Arial" font-size="21" font-weight="bold" fill="#182433">Graded transition</text>
<text x="200" y="84" text-anchor="middle" font-family="Arial" font-size="16" fill="#344054">E-SG3 effective medium?</text>
<text x="200" y="115" text-anchor="middle" font-family="Arial" font-size="13" fill="#344054">8 hypothetical impedance steps</text>
</g>
<g transform="translate(715,0)">
<rect x="0" y="0" width="285" height="150" rx="8" fill="#e4d2c9" stroke="#334155" stroke-width="2"/>
<text x="142" y="55" text-anchor="middle" font-family="Arial" font-size="21" font-weight="bold" fill="#182433">Backing</text>
<text x="142" y="84" text-anchor="middle" font-family="Arial" font-size="16" fill="#344054">6061-T6 / UHMWPE</text>
<text x="142" y="115" text-anchor="middle" font-family="Arial" font-size="13" fill="#344054">Semi-infinite load in model</text>
</g>
<path d="M 122 0 L 122 20 M 112 12 L 122 22 L 132 12" fill="none" stroke="#c2410c" stroke-width="4" stroke-linecap="round"/>
<path d="M 857 0 L 857 20 M 847 12 L 857 22 L 867 12" fill="none" stroke="#247c68" stroke-width="4" stroke-linecap="round"/>
</g>
<text x="600" y="340" text-anchor="middle" font-family="Arial" font-size="14" fill="#475467">The transition is currently a mathematical impedance profile, not a homogenized SG3 result.</text>
<text x="600" y="365" text-anchor="middle" font-family="Arial" font-size="14" fill="#475467">The 1D model excludes shear, lateral dispersion, damage, fracture, delamination and shock nonlinearity.</text>
</svg>'''
    path.write_text(svg, encoding="utf-8")


def build_materials() -> tuple[list[Material], list[Material]]:
    # Primary values: DEVCOM ARL-TR-9130 (2020) and WSU 6061-T6 wave model report.
    b4c = Material(
        "B4C sintered", 2500.0, 14500.0,
        "ARL-TR-9130 table 1: density 2.50 g/cm3; longitudinal velocity 14.5 km/s",
        "https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9130.pdf",
    )
    sic = Material(
        "SiC sintered", 3180.0, 12000.0,
        "ARL-TR-9130 table 1: density 3.18 g/cm3; longitudinal velocity 12.0 km/s",
        "https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9130.pdf",
        "The report's tabulated impedance (37.5 MRayl) differs slightly from rho*c (38.16 MRayl); this model recomputes Z=rho*c.",
    )
    al = Material(
        "6061-T6 aluminum", 2700.0, 6430.0,
        "WSU ISP internal report: measured density 2.70 +/- 0.02 g/cm3 and longitudinal speed 6.43 +/- 0.02 km/s",
        "https://shock.wsu.edu/documents/2025/03/06-01-internal-report.pdf",
    )
    # UHMWPE: derived screening interval from literature typical E, nu and specific gravity.
    rho_pe = 935.0
    nu_pe = 0.46
    pe_low_c = longitudinal_speed_isotropic(0.8e9, nu_pe, rho_pe)
    pe_high_c = longitudinal_speed_isotropic(1.6e9, nu_pe, rho_pe)
    pe_low = Material(
        "UHMWPE isotropic proxy (E=0.8 GPa)", rho_pe, pe_low_c,
        "Derived from typical specific gravity 0.93-0.94, nu=0.46 and tensile modulus 0.8-1.6 GPa",
        "https://www.diva-portal.org/smash/get/diva2%3A1543004/FULLTEXT01.pdf",
        "Illustrative small-strain isotropic proxy only; not a measured high-rate longitudinal velocity or a Dyneema laminate model.",
    )
    pe_high = Material(
        "UHMWPE isotropic proxy (E=1.6 GPa)", rho_pe, pe_high_c,
        "Upper-end derived proxy from the same typical-property range",
        "https://www.diva-portal.org/smash/get/diva2%3A1543004/FULLTEXT01.pdf",
        "Illustrative small-strain isotropic proxy only; not a measured high-rate longitudinal velocity or a Dyneema laminate model.",
    )
    return [b4c, sic], [al, pe_low, pe_high]


def run_study(output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    ceramics, backings = build_materials()
    pairs = [
        (ceramics[0], backings[0]),
        (ceramics[1], backings[0]),
        (ceramics[0], backings[1]),
        (ceramics[0], backings[2]),
    ]
    comparisons = [analyze_pair(front, backing, n_layers=8) for front, backing in pairs]
    _write_svg_plot({"comparisons": comparisons}, output_dir / "reflection_screening.svg")
    comparison_summaries = []
    for comp in comparisons:
        comparison_summaries.append({k: v for k, v in comp.items() if k != "q_sweep"})
    results = {
        "title": "E-SG3 graded-interface first-pass screening",
        "model_class": "1D, normal-incidence, linear, lossless longitudinal-wave transfer matrix",
        "status": "screening only; effective E-SG3 properties not measured or homogenized",
        "normalization": "q = f*D/c_front; D is total synthetic graded-layer thickness",
        "gradient": "8 equal-thickness sublayers; logarithmic interpolation of target impedance and wave speed",
        "interpretation": [
            "A reduction in reflected energy in this model means increased transmission into the backing half-space, not absorption.",
            "At q -> 0 the finite transition approaches the abrupt-interface result.",
            "The gradient profile is a mathematical target and is not derived from SG3 strut geometry or relative density.",
            "No SEA is reported because no measured E-SG3 compression stress-strain curve or measured specimen density is available.",
            "The UHMWPE cases are broad small-strain isotropic proxies; polymer rate dependence and laminate anisotropy are not represented.",
            "This is not a ballistic, hypervelocity, blast, fracture, delamination or protective-performance prediction."
        ],
        "sources": [
            {"citation": "Brennan, Golt & Ivill, DEVCOM ARL-TR-9130 (Dec 2020), Table 1", "url": "https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9130.pdf"},
            {"citation": "Mamun, Winey & Gupta, Material Model for 6061-T6 Aluminum for Use in Wave Propagation Simulations, WSU ISP Internal Report (Nov 2006)", "url": "https://shock.wsu.edu/documents/2025/03/06-01-internal-report.pdf"},
            {"citation": "Vadivel, Development of New Multiscale Polymer Composites for Water Lubricated Tribological Contacts, Luleå University of Technology doctoral thesis (2021), Table 1.2", "url": "https://www.diva-portal.org/smash/get/diva2%3A1543004/FULLTEXT01.pdf"},
            {"citation": "Shinde et al., Towards an Ideal Energy Absorber, JMMP 6(6), 140 (2022)", "url": "https://doi.org/10.3390/jmmp6060140"},
            {"citation": "An Analytical Study of a Periodic Multilayered Medium, ACOUSTICS 2017", "url": "https://www.acoustics.asn.au/conference_proceedings/AAS2017/papers/p45.pdf"},
        ],
        "comparisons": comparison_summaries,
        "sea": {
            "status": "NOT COMPUTED",
            "reason": "No measured stress-strain curve and measured density for an E-SG3 specimen are available.",
            "equation": "SEA = integral_0^epsD sigma(eps) d(eps) / rho",
            "required_input": "CSV with engineering strain and measured compressive stress_MPa, specimen bulk density_kg_m3, and explicitly chosen densification_strain.",
        },
    }
    (output_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    _write_svg_stack(output_dir / "graded_stack_concept.svg")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).parent)
    parser.add_argument("--sea-csv", type=Path, help="Optional measured compression curve CSV with strain,stress_mpa columns")
    parser.add_argument("--density-kg-m3", type=float, help="Measured specimen bulk density for SEA")
    parser.add_argument("--densification-strain", type=float, help="Explicit strain cutoff for SEA integration")
    args = parser.parse_args()

    results = run_study(args.out_dir)
    if args.sea_csv:
        if args.density_kg_m3 is None or args.densification_strain is None:
            parser.error("--sea-csv requires --density-kg-m3 and --densification-strain")
        with args.sea_csv.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if not rows or not {"strain", "stress_mpa"}.issubset(rows[0]):
            raise SystemExit("SEA CSV must contain strain,stress_mpa columns and measured rows")
        sea = sea_from_stress_strain(
            [float(row["strain"]) for row in rows],
            [float(row["stress_mpa"]) for row in rows],
            args.density_kg_m3,
            args.densification_strain,
        )
        results["sea"] = sea
        (args.out_dir / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(sea, indent=2))
    print(f"Wrote {args.out_dir / 'results.json'}")
    print(f"Wrote {args.out_dir / 'reflection_screening.svg'}")
    print(f"Wrote {args.out_dir / 'graded_stack_concept.svg'}")
    for comp in results["comparisons"]:
        a = comp["abrupt_interface_reflection_energy_fraction"]
        g = comp["at_q_equals_1"]["graded_reflection_energy_fraction"]
        print(f"{comp['front']['name']} -> {comp['backing']['name']}: abrupt R_E={a:.4f}; 8-layer q=1 R_E={g:.4f}")
    print("SEA: NOT COMPUTED (no measured E-SG3 compression curve)")


if __name__ == "__main__":
    main()
