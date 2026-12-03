#!/usr/bin/env python3
"""Rigid-jointed 3D Euler-Bernoulli frame screen for finite-radius E-SG3-T.

The model represents each SG3 member as a circular, straight, prismatic beam.
Members are rigidly connected at graph vertices. The four outer tetrahedron
vertices receive an affine symmetric-strain displacement; all other
translational and rotational degrees of freedom are statically condensed.

This is a reduced-order frame model. It is not a solid/shell FEM model of the
spherical CAD nodes, does not model junction stress concentrations, and does
not include buckling, imperfections, contact, plasticity, damage or fracture.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

try:
    from .sg3_finite_radius import build_sg3, embed
except ImportError:  # direct script execution
    from sg3_finite_radius import build_sg3, embed


def local_frame(p1: np.ndarray, p2: np.ndarray) -> np.ndarray:
    """Rows of the local-to-global direction-cosine matrix."""
    ex = np.asarray(p2, dtype=float) - np.asarray(p1, dtype=float)
    ex /= np.linalg.norm(ex)
    reference = np.array([0.0, 0.0, 1.0])
    if abs(float(ex @ reference)) > 0.9:
        reference = np.array([0.0, 1.0, 0.0])
    ey = np.cross(reference, ex)
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    ez /= np.linalg.norm(ez)
    return np.vstack((ex, ey, ez))


def local_euler_bernoulli_stiffness(
    young_modulus: float,
    poisson_ratio: float,
    radius: float,
    length: float,
) -> np.ndarray:
    """12x12 local stiffness, DOF order [u,v,w,rx,ry,rz] at each end."""
    if young_modulus <= 0 or radius <= 0 or length <= 0:
        raise ValueError("E, radius and length must be positive")
    if not (-0.99 < poisson_ratio < 0.49):
        raise ValueError("Poisson ratio must lie in (-0.99, 0.49)")

    shear_modulus = young_modulus / (2.0 * (1.0 + poisson_ratio))
    area = math.pi * radius**2
    second_moment = math.pi * radius**4 / 4.0
    polar_moment = math.pi * radius**4 / 2.0

    stiffness = np.zeros((12, 12), dtype=float)

    # Axial extension: local u at nodes 1 and 2.
    axial = young_modulus * area / length
    stiffness[np.ix_([0, 6], [0, 6])] += axial * np.array(
        [[1.0, -1.0], [-1.0, 1.0]]
    )

    # Saint-Venant torsion: local rx at nodes 1 and 2.
    torsion = shear_modulus * polar_moment / length
    stiffness[np.ix_([3, 9], [3, 9])] += torsion * np.array(
        [[1.0, -1.0], [-1.0, 1.0]]
    )

    # Bending in local x-y plane: v displacement and rz rotation.
    indices = [1, 5, 7, 11]
    bending_z = young_modulus * second_moment / length**3 * np.array(
        [
            [12.0, 6.0*length, -12.0, 6.0*length],
            [6.0*length, 4.0*length**2, -6.0*length, 2.0*length**2],
            [-12.0, -6.0*length, 12.0, -6.0*length],
            [6.0*length, 2.0*length**2, -6.0*length, 4.0*length**2],
        ]
    )
    stiffness[np.ix_(indices, indices)] += bending_z

    # Bending in local x-z plane: w displacement and ry rotation.
    indices = [2, 4, 8, 10]
    bending_y = young_modulus * second_moment / length**3 * np.array(
        [
            [12.0, -6.0*length, -12.0, -6.0*length],
            [-6.0*length, 4.0*length**2, 6.0*length, 2.0*length**2],
            [-12.0, 6.0*length, 12.0, 6.0*length],
            [-6.0*length, 2.0*length**2, 6.0*length, 4.0*length**2],
        ]
    )
    stiffness[np.ix_(indices, indices)] += bending_y
    return stiffness


def global_element_stiffness(
    p1: np.ndarray,
    p2: np.ndarray,
    radius: float,
    poisson_ratio: float,
) -> np.ndarray:
    """Transform one circular beam element into global coordinates."""
    length = float(np.linalg.norm(p2 - p1))
    local = local_euler_bernoulli_stiffness(
        young_modulus=1.0,
        poisson_ratio=poisson_ratio,
        radius=radius,
        length=length,
    )
    rotation = local_frame(p1, p2)
    transform = np.zeros((12, 12), dtype=float)
    for block in range(4):
        transform[3*block:3*block+3, 3*block:3*block+3] = rotation
    return transform.T @ local @ transform


def affine_corner_strain_map(points: np.ndarray, corner_ids: list[int]) -> np.ndarray:
    """Map engineering strain [xx,yy,zz,yz,xz,xy] to corner translations.

    All prescribed corner rotations are zero, as appropriate for a symmetric
    infinitesimal strain field without macroscopic rigid-body rotation.
    """
    mapping = np.zeros((24, 6), dtype=float)
    for local_index, vertex_id in enumerate(corner_ids):
        x, y, z = points[vertex_id]
        mapping[6*local_index:6*local_index+3, :] = [
            [x, 0.0, 0.0, 0.0, z/2.0, y/2.0],
            [0.0, y, 0.0, z/2.0, 0.0, x/2.0],
            [0.0, 0.0, z, y/2.0, x/2.0, 0.0],
        ]
    return mapping


def frame_corner_stiffness(
    level: int,
    alpha: float = 0.05,
    poisson_ratio: float = 0.25,
) -> dict:
    """Assemble frame network and statically condense to four outer corners."""
    vertices, edges = build_sg3(level)
    points = embed(vertices, level)
    n_vertices = len(vertices)
    global_stiffness = np.zeros((6*n_vertices, 6*n_vertices), dtype=float)

    for a, b in edges:
        length = float(np.linalg.norm(points[b] - points[a]))
        radius = alpha * length
        element = global_element_stiffness(
            points[a], points[b], radius, poisson_ratio
        )
        dofs = np.r_[
            np.arange(6*a, 6*a+6),
            np.arange(6*b, 6*b+6),
        ]
        global_stiffness[np.ix_(dofs, dofs)] += element

    scale = 2**level
    corner_ids = [
        vertices.index(tuple(scale if j == k else 0 for j in range(4)))
        for k in range(4)
    ]
    boundary_dofs = np.array(
        [6*v+dof for v in corner_ids for dof in range(6)], dtype=int
    )
    boundary_set = set(boundary_dofs.tolist())
    internal_dofs = np.array(
        [dof for dof in range(6*n_vertices) if dof not in boundary_set],
        dtype=int,
    )

    kbb = global_stiffness[np.ix_(boundary_dofs, boundary_dofs)]
    kbi = global_stiffness[np.ix_(boundary_dofs, internal_dofs)]
    kib = global_stiffness[np.ix_(internal_dofs, boundary_dofs)]
    kii = global_stiffness[np.ix_(internal_dofs, internal_dofs)]
    kii = (kii + kii.T) / 2.0
    internal_eigenvalues = np.linalg.eigvalsh(kii)
    if internal_eigenvalues[0] <= 0:
        raise ArithmeticError("internal frame degrees of freedom are not positive definite")

    condensed = kbb - kbi @ np.linalg.solve(kii, kib)
    condensed = (condensed + condensed.T) / 2.0
    strain_map = affine_corner_strain_map(points, corner_ids)
    tetrahedron_volume = math.sqrt(2.0) / 12.0
    tensor = strain_map.T @ condensed @ strain_map / tetrahedron_volume
    tensor = (tensor + tensor.T) / 2.0

    eigenvalues = np.linalg.eigvalsh(tensor)
    compliance = np.linalg.inv(tensor)
    young_ratios = [float(1.0 / compliance[i, i]) for i in range(3)]
    shear_ratios = [float(1.0 / compliance[i, i]) for i in range(3, 6)]
    poisson = {
        f"nu_{i+1}{j+1}": float(-compliance[j, i] / compliance[i, i])
        for i in range(3) for j in range(3) if i != j
    }

    return {
        "level": level,
        "vertices": n_vertices,
        "members": len(edges),
        "model": "3D Euler-Bernoulli circular beam elements; rigid joints",
        "boundary_condition": (
            "symmetric affine small-strain translations prescribed at four outer "
            "corners; corner rotations zero; all internal translations and "
            "rotations statically condensed"
        ),
        "alpha_radius_over_member_length": alpha,
        "parent_poisson_ratio": poisson_ratio,
        "C_over_E_voigt_order": [
            "exx", "eyy", "ezz", "gamma_yz", "gamma_xz", "gamma_xy"
        ],
        "C_over_E": tensor.tolist(),
        "C_over_E_eigenvalues": eigenvalues.tolist(),
        "Young_modulus_over_parent_E_xyz": young_ratios,
        "shear_modulus_over_parent_E_yz_xz_xy": shear_ratios,
        "effective_Poisson_ratios": poisson,
        "condition_number": float(eigenvalues[-1] / eigenvalues[0]),
        "minimum_internal_stiffness_eigenvalue": float(internal_eigenvalues[0]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--levels", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--poisson-ratio", type=float, default=0.25)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("beam_frame_results.json"))
    args = parser.parse_args()
    results = {
        "title": "E-SG3-T rigid-jointed Euler-Bernoulli frame screening",
        "status": "reduced-order beam-frame model; not solid/shell FEM or experiment",
        "assumptions": {
            "member_section": "solid circular",
            "member_radius": "alpha * member length",
            "beam_theory": "Euler-Bernoulli bending plus Saint-Venant torsion",
            "joint_condition": "rigid translations and rotations at graph vertices",
            "node_geometry": "spherical CAD caps are not separately meshed; node stress concentrations omitted",
            "material": "homogeneous isotropic linear elastic parent with E normalized to 1",
            "poisson_ratio": args.poisson_ratio,
            "loads": "six independent infinitesimal symmetric strain modes",
            "excluded": [
                "Timoshenko shear deformation", "geometric nonlinearity",
                "member buckling", "node stress concentration",
                "initial imperfections", "contact", "plasticity", "damage",
                "fracture", "periodic bulk homogenisation"
            ],
        },
        "levels": [
            frame_corner_stiffness(level, args.alpha, args.poisson_ratio)
            for level in args.levels
        ],
    }
    args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
