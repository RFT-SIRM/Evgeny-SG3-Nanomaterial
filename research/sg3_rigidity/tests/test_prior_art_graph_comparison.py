from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from compare_prior_art_graph import compare_geometry_arrays  # noqa: E402
from sg3_isostatic_rigidity import build_sg3, embed  # noqa: E402


def test_comparator_recovers_same_graph_after_rigid_transform_scale_and_relabeling():
    level = 3
    vertices, edges, _ = build_sg3(level)
    points = embed(vertices, level)

    angle = 0.73
    rotation_z = np.array(
        [
            [np.cos(angle), -np.sin(angle), 0.0],
            [np.sin(angle), np.cos(angle), 0.0],
            [0.0, 0.0, 1.0],
        ]
    )
    reflected = np.diag([-1.0, 1.0, 1.0])
    transform = rotation_z @ reflected
    scale = 17.25
    translation = np.array([8.0, -3.0, 2.5])
    source_points = (points @ transform) * scale + translation

    # Deliberately permute source node IDs and edge ordering/directions.
    permutation = np.random.default_rng(20261204).permutation(len(points))
    old_to_new = np.empty(len(points), dtype=int)
    old_to_new[permutation] = np.arange(len(points))
    source_points = source_points[permutation]
    source_edges = np.array(
        [
            (old_to_new[b], old_to_new[a]) if i % 2 else
            (old_to_new[a], old_to_new[b])
            for i, (a, b) in enumerate(reversed(edges))
        ],
        dtype=int,
    )
    source_conn = source_edges + 1  # MATLAB uses one-based node indices.

    source_fixity = np.full((3, len(points)), np.nan)
    source_corner_ids = [
        vertices.index(tuple((2**level) if axis == corner else 0 for axis in range(4)))
        for corner in range(4)
    ]
    source_fixity[:, old_to_new[source_corner_ids]] = 0.0

    result = compare_geometry_arrays(source_points, source_conn, source_fixity)
    assert result["identical_geometry_and_connectivity"] is True
    assert result["generated_vertex_count"] == 130
    assert result["source_edge_count"] == 384
    assert result["all_nodes_matched_uniquely"] is True
    assert result["edge_set_symmetric_difference_count"] == 0
    assert result["source_rigidity_matrix_shape"] == [384, 390]
    assert result["source_rigidity_matrix_numerical_rank"] == 384
    assert result["source_rigidity_matrix_right_nullity"] == 6
    assert result["source_has_only_six_rigid_body_modes"] is True
    assert result["coordinate_max_residual_source_units"] < 1e-8


def test_comparator_rejects_a_changed_connectivity_edge():
    level = 3
    vertices, edges, _ = build_sg3(level)
    points = embed(vertices, level)
    corner_ids = [
        vertices.index(tuple((2**level) if axis == corner else 0 for axis in range(4)))
        for corner in range(4)
    ]
    fixity = np.full((3, len(points)), np.nan)
    fixity[:, corner_ids] = 0.0

    changed = list(edges)
    existing = set(edges)
    first = changed[-1][0]
    replacement = next(
        node for node in range(len(points))
        if node != first and tuple(sorted((first, node))) not in existing
    )
    changed[-1] = (first, replacement)

    result = compare_geometry_arrays(points, np.array(changed) + 1, fixity)
    assert result["coordinates_congruent_up_to_rigid_transform_and_scale"] is True
    assert result["edges_identical_after_node_mapping"] is False
    assert result["identical_geometry_and_connectivity"] is False
