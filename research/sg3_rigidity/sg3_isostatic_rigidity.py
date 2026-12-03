#!/usr/bin/env python3
"""Reproduce the first-pass bar-and-joint rigidity audit for RFT SG3.

The recursive graph and embedding follow the public RFT-QPU-Sierpinski
implementation in engineering/physical_prototype/src/rft_qpu/sg3.py.

This is a structural-topology calculation, not a strength or fracture model.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.linalg import svdvals


def build_sg3(level: int):
    """Build SG_3(level), preserving the recursive integer-barycentric graph."""
    if level < 0:
        raise ValueError("level must be non-negative")
    d = 3
    corners = [tuple(1 if k == i else 0 for k in range(d + 1)) for i in range(d + 1)]
    vertices = list(corners)
    edges = {(i, j) for i in range(d + 1) for j in range(i + 1, d + 1)}
    cells = [tuple(range(d + 1))]

    for step in range(1, level + 1):
        half = 2 ** (step - 1)
        new_vertices: list[tuple[int, ...]] = []
        index: dict[tuple[int, ...], int] = {}
        maps: list[dict[int, int]] = []
        for corner in range(d + 1):
            local_map: dict[int, int] = {}
            for old_i, q in enumerate(vertices):
                p = tuple(q[k] + (half if k == corner else 0) for k in range(d + 1))
                if p not in index:
                    index[p] = len(new_vertices)
                    new_vertices.append(p)
                local_map[old_i] = index[p]
            maps.append(local_map)

        new_edges: set[tuple[int, int]] = set()
        new_cells: list[tuple[int, ...]] = []
        for local_map in maps:
            for a, b in edges:
                new_edges.add(tuple(sorted((local_map[a], local_map[b]))))
            for cell in cells:
                new_cells.append(tuple(local_map[v] for v in cell))
        vertices, edges, cells = new_vertices, new_edges, new_cells

    return vertices, sorted(edges), cells


def regular_tetrahedron() -> np.ndarray:
    return np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.5, math.sqrt(3.0) / 2.0, 0.0],
            [0.5, math.sqrt(3.0) / 6.0, math.sqrt(2.0 / 3.0)],
        ],
        dtype=float,
    )


def embed(vertices, level: int) -> np.ndarray:
    """Embed integer barycentric numerators into a unit-edge regular tetrahedron."""
    bary = np.asarray(vertices, dtype=float) / float(2**level)
    return bary @ regular_tetrahedron()


def rigidity_matrix(points: np.ndarray, edges: list[tuple[int, int]]) -> np.ndarray:
    """Central-force rigidity matrix with each edge direction normalized."""
    matrix = np.zeros((len(edges), 3 * len(points)), dtype=float)
    for row, (i, j) in enumerate(edges):
        delta = points[i] - points[j]
        length = float(np.linalg.norm(delta))
        if not math.isfinite(length) or length <= 0:
            raise ArithmeticError(f"invalid edge length for ({i}, {j})")
        direction = delta / length
        matrix[row, 3 * i : 3 * i + 3] = direction
        matrix[row, 3 * j : 3 * j + 3] = -direction
    return matrix


def symbolic_body_joint_certificate() -> dict:
    """Exact 18-constraint rank check for four rigid bodies joined pairwise.

    Each body has six infinitesimal rigid-body DOFs. Each of the six pairs
    shares one spherical joint at the corresponding parent-edge midpoint.
    The first 18 columns form a non-singular minor.
    """
    import sympy as sp

    root2, root3 = sp.sqrt(2), sp.sqrt(3)
    p = [
        sp.Matrix([0, 0, 0]),
        sp.Matrix([1, 0, 0]),
        sp.Matrix([sp.Rational(1, 2), root3 / 2, 0]),
        sp.Matrix([sp.Rational(1, 2), root3 / 6, sp.sqrt(sp.Rational(2, 3))]),
    ]

    def skew(x):
        a, b, c = x
        return sp.Matrix([[0, -c, b], [c, 0, -a], [-b, a, 0]])

    constraints = sp.zeros(18, 24)
    row = 0
    for i in range(4):
        for j in range(i + 1, 4):
            joint = (p[i] + p[j]) / 2
            # Rigid-body point velocity: t + omega x joint = t - [joint]_x omega.
            block = sp.Matrix.hstack(sp.eye(3), -skew(joint))
            for r in range(3):
                constraints[row + r, 6 * i : 6 * i + 6] = block[r, :]
                constraints[row + r, 6 * j : 6 * j + 6] = -block[r, :]
            row += 3

    minor = constraints[:, 0:18]
    determinant = sp.simplify(minor.det())
    rank = int(constraints.rank())
    return {
        "matrix_shape": [18, 24],
        "exact_rank": rank,
        "minor_columns_zero_based": list(range(18)),
        "minor_determinant_exact": str(sp.simplify(determinant)),
        "minor_determinant_nonzero": determinant != 0,
    }


def main() -> None:
    rows = []
    for level in range(1, 4):
        vertices, edges, _cells = build_sg3(level)
        points = embed(vertices, level)
        matrix = rigidity_matrix(points, edges)
        singular_values = svdvals(matrix)
        tolerance = max(matrix.shape) * np.finfo(float).eps * singular_values[0]
        rank = int(np.count_nonzero(singular_values > tolerance))
        n = len(vertices)
        expected_edges = 6 * 4**level
        expected_vertices = (4 ** (level + 1) + 4) // 2
        row = {
            "level": level,
            "vertices": n,
            "edges": len(edges),
            "expected_vertices": expected_vertices,
            "expected_edges": expected_edges,
            "3N_minus_6": 3 * n - 6,
            "rigidity_matrix_shape": list(matrix.shape),
            "numerical_rank": rank,
            "right_nullity": 3 * n - rank,
            "smallest_nonrigid_singular_value": float(singular_values[-1]),
            "largest_singular_value": float(singular_values[0]),
            "condition_number_nonrigid": float(singular_values[0] / singular_values[-1]),
            "edge_length_min": float(min(np.linalg.norm(points[i] - points[j]) for i, j in edges)),
            "edge_length_max": float(max(np.linalg.norm(points[i] - points[j]) for i, j in edges)),
        }
        if len(edges) != expected_edges or n != expected_vertices:
            raise AssertionError(f"SG3 count mismatch at level {level}: {row}")
        if rank != 3 * n - 6:
            raise AssertionError(f"SG3 rigidity rank mismatch at level {level}: {row}")
        rows.append(row)

    # Explicit check: deleting one bar from level 1 creates one extra infinitesimal mode.
    v1, e1, _ = build_sg3(1)
    R1 = rigidity_matrix(embed(v1, 1), e1)
    s_without_one = svdvals(R1[:-1, :])
    tol_without_one = max(R1[:-1, :].shape) * np.finfo(float).eps * s_without_one[0]
    rank_without_one = int(np.count_nonzero(s_without_one > tol_without_one))
    missing_bar = {
        "level": 1,
        "bars_removed": 1,
        "rank_after_removal": rank_without_one,
        "right_nullity_after_removal": 3 * len(v1) - rank_without_one,
    }

    # First-order beam-volume estimate. alpha = beam radius / beam length.
    # Nodes, fillets, overlaps, and shell faces are deliberately omitted.
    alpha = 0.05
    density = []
    coefficient = 36.0 * math.sqrt(2.0) * math.pi
    for level in range(1, 6):
        rho = coefficient * alpha**2 / (2**level)
        density.append({
            "level": level,
            "radius_over_member_length": alpha,
            "idealized_relative_density": rho,
            "approx_percent": 100.0 * rho,
        })

    result = {
        "scope": "ideal central-force SG3 framework; not a strength, buckling, fracture, or material-constitutive model",
        "levels": rows,
        "one_bar_removal": missing_bar,
        "four_body_joint_certificate": symbolic_body_joint_certificate(),
        "beam_volume_estimate": {
            "assumptions": [
                "outer regular tetrahedron edge length L",
                "all SG3 members have length L/2^m",
                "circular members with radius/member-length ratio alpha=0.05",
                "sum of cylinder volumes; ignores node volume and cylinder overlap",
            ],
            "formula": "rho_rel ~= 36*sqrt(2)*pi*2^(-m)*alpha^2 for fixed alpha=r/member_length",
            "levels": density,
        },
    }
    output = Path(__file__).with_name("sg3_rigidity_results.json")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"\nWrote {output}")


if __name__ == "__main__":
    main()
