from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import svdvals

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sg3_isostatic_rigidity import (  # noqa: E402
    build_sg3,
    embed,
    rigidity_matrix,
    symbolic_body_joint_certificate,
)


def matrix_rank(matrix: np.ndarray) -> int:
    values = svdvals(matrix)
    tolerance = max(matrix.shape) * np.finfo(float).eps * values[0]
    return int(np.count_nonzero(values > tolerance))


def test_graph_counts_and_rigidity_levels_one_to_three():
    expected = {1: (10, 24), 2: (34, 96), 3: (130, 384)}
    for level, (n_vertices, n_edges) in expected.items():
        vertices, edges, _cells = build_sg3(level)
        matrix = rigidity_matrix(embed(vertices, level), edges)
        rank = matrix_rank(matrix)
        assert len(vertices) == n_vertices
        assert len(edges) == n_edges
        assert rank == 3 * n_vertices - 6


def test_exact_four_body_joint_certificate():
    certificate = symbolic_body_joint_certificate()
    assert certificate["matrix_shape"] == [18, 24]
    assert certificate["exact_rank"] == 18
    assert certificate["minor_determinant_nonzero"] is True
    assert certificate["minor_determinant_exact"] == "-sqrt(2)/1024"


def test_removing_one_level_one_bar_adds_an_internal_mode():
    vertices, edges, _cells = build_sg3(1)
    matrix = rigidity_matrix(embed(vertices, 1), edges)
    rank = matrix_rank(matrix[:-1, :])
    assert rank == 23
    assert 3 * len(vertices) - rank == 7
