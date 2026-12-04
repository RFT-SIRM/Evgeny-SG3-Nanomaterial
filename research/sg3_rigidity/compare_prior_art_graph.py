#!/usr/bin/env python3
"""Compare E-SG3 level 3 with the authors' public Sierpinski-truss dataset.

The third-party MATLAB file is not redistributed here. Download it from the URL
recorded in docs/PRIOR_ART_GRAPH_COMPARISON.md, then run this script with its
local path. The comparison allows a rigid transform, uniform scale, node
renumbering, and arbitrary edge ordering/direction.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import loadmat
from scipy.spatial import cKDTree

from sg3_isostatic_rigidity import build_sg3, embed, rigidity_matrix


def _validate_source_arrays(
    coord: np.ndarray, conn: np.ndarray, fixity: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    coord = np.asarray(coord, dtype=float)
    conn_raw = np.asarray(conn)
    fixity = np.asarray(fixity, dtype=float)

    if coord.ndim != 2 or coord.shape[1] != 3:
        raise ValueError("coord must have shape (n_nodes, 3)")
    if not np.isfinite(coord).all():
        raise ValueError("coord contains non-finite values")
    if conn_raw.ndim != 2 or conn_raw.shape[1] != 2:
        raise ValueError("conn must have shape (n_elements, 2)")
    if not np.issubdtype(conn_raw.dtype, np.integer):
        if not np.isfinite(conn_raw).all() or not np.equal(
            conn_raw, np.floor(conn_raw)
        ).all():
            raise ValueError("conn must contain integer, one-based node indices")
    conn_1based = conn_raw.astype(int)
    if conn_1based.size == 0:
        raise ValueError("conn is empty")
    if conn_1based.min() < 1 or conn_1based.max() > len(coord):
        raise ValueError("conn contains an out-of-range one-based node index")
    conn0 = conn_1based - 1
    if np.any(conn0[:, 0] == conn0[:, 1]):
        raise ValueError("conn contains a self-loop")
    edge_set = {tuple(sorted(edge)) for edge in conn0.tolist()}
    if len(edge_set) != len(conn0):
        raise ValueError("conn contains duplicate undirected edges")
    if fixity.shape != (3, len(coord)):
        raise ValueError("fixity must have shape (3, n_nodes)")
    fixed_nodes = np.flatnonzero(np.all(fixity == 0.0, axis=0))
    if len(fixed_nodes) != 4:
        raise ValueError(
            "expected four outer support nodes fixed in all three translational DOFs"
        )
    return coord, conn0, fixed_nodes


def _kabsch(
    source: np.ndarray, target: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return row-vector rotation R and centroids for source @ R + translation."""
    source_centre = source.mean(axis=0)
    target_centre = target.mean(axis=0)
    u, _singular_values, vt = np.linalg.svd(
        (source - source_centre).T @ (target - target_centre)
    )
    rotation = u @ vt  # Reflection is allowed; node labelling has no handedness.
    return rotation, source_centre, target_centre


def compare_geometry_arrays(
    coord: np.ndarray,
    conn: np.ndarray,
    fixity: np.ndarray,
    *,
    level: int = 3,
    relative_coordinate_tolerance: float = 1e-8,
) -> dict[str, Any]:
    """Compare MATLAB coordinates/connectivity with the recursive SG3 graph."""
    target, target_edges, fixed_nodes = _validate_source_arrays(coord, conn, fixity)
    vertices, edges, _cells = build_sg3(level)
    if len(vertices) != len(target):
        raise AssertionError(
            f"vertex count mismatch: generated {len(vertices)}, source {len(target)}"
        )
    if len(edges) != len(target_edges):
        raise AssertionError(
            f"edge count mismatch: generated {len(edges)}, source {len(target_edges)}"
        )

    generated = embed(vertices, level)
    generated_corner_ids = [
        vertices.index(tuple((2**level) if axis == corner else 0 for axis in range(4)))
        for corner in range(4)
    ]
    generated_corner_coords = generated[generated_corner_ids]
    source_corner_coords = target[fixed_nodes]

    generated_edge_lengths = np.array(
        [np.linalg.norm(generated[a] - generated[b]) for a, b in edges]
    )
    source_edge_lengths = np.linalg.norm(
        target[target_edges[:, 0]] - target[target_edges[:, 1]], axis=1
    )
    generated_length = float(np.median(generated_edge_lengths))
    source_length = float(np.median(source_edge_lengths))
    if generated_length <= 0 or source_length <= 0:
        raise ValueError("non-positive median edge length")
    scale = source_length / generated_length

    best: tuple[float, tuple[int, ...], np.ndarray, np.ndarray, np.ndarray] | None = None
    for permutation in itertools.permutations(range(4)):
        aligned_target_corners = source_corner_coords[list(permutation)]
        rotation, source_centre, target_centre = _kabsch(
            generated_corner_coords * scale, aligned_target_corners
        )
        fitted_corners = (
            (generated_corner_coords * scale - source_centre) @ rotation
            + target_centre
        )
        residual = float(
            np.sqrt(
                np.mean(
                    np.sum((fitted_corners - aligned_target_corners) ** 2, axis=1)
                )
            )
        )
        if best is None or residual < best[0]:
            best = (
                residual,
                permutation,
                rotation,
                source_centre,
                target_centre,
            )

    assert best is not None
    corner_rms, corner_permutation, rotation, source_centre, target_centre = best
    fitted = (generated * scale - source_centre) @ rotation + target_centre

    distances, mapping = cKDTree(target).query(fitted, k=1)
    unique_mapping = len(np.unique(mapping)) == len(mapping)
    max_coordinate_residual = float(np.max(distances))
    mean_coordinate_residual = float(np.mean(distances))
    coordinate_tolerance = max(
        np.finfo(float).eps * source_length * 256,
        relative_coordinate_tolerance * source_length,
    )

    mapped_edges = {
        tuple(sorted((int(mapping[a]), int(mapping[b])))) for a, b in edges
    }
    source_edge_set = {tuple(sorted(edge)) for edge in target_edges.tolist()}
    missing_from_source = source_edge_set - mapped_edges
    missing_from_generated = mapped_edges - source_edge_set

    coordinates_congruent = (
        unique_mapping and max_coordinate_residual <= coordinate_tolerance
    )
    edges_identical = not missing_from_source and not missing_from_generated
    identical_model = coordinates_congruent and edges_identical

    source_edge_list = sorted(source_edge_set)
    source_rigidity = rigidity_matrix(target, source_edge_list)
    singular_values = np.linalg.svd(source_rigidity, compute_uv=False)
    rank_tolerance = (
        max(source_rigidity.shape) * np.finfo(float).eps * singular_values[0]
    )
    source_rank = int(np.count_nonzero(singular_values > rank_tolerance))
    source_nullity = 3 * len(target) - source_rank
    nonrigid_condition = (
        float(singular_values[0] / singular_values[-1])
        if singular_values[-1] > rank_tolerance
        else None
    )

    return {
        "comparison": "recursive SG3 graph against third-party coordinate/connectivity data",
        "level": level,
        "generated_vertex_count": len(vertices),
        "source_vertex_count": len(target),
        "generated_edge_count": len(edges),
        "source_edge_count": len(target_edges),
        "source_fixed_corner_node_indices_zero_based": fixed_nodes.tolist(),
        "corner_permutation_source_order": list(corner_permutation),
        "uniform_scale_source_units_per_generated_unit": scale,
        "source_median_edge_length": source_length,
        "coordinate_max_residual_source_units": max_coordinate_residual,
        "coordinate_mean_residual_source_units": mean_coordinate_residual,
        "corner_alignment_rms_source_units": corner_rms,
        "coordinate_tolerance_source_units": coordinate_tolerance,
        "all_nodes_matched_uniquely": unique_mapping,
        "coordinates_congruent_up_to_rigid_transform_and_scale": coordinates_congruent,
        "edge_set_symmetric_difference_count": (
            len(missing_from_source) + len(missing_from_generated)
        ),
        "edges_identical_after_node_mapping": edges_identical,
        "source_rigidity_matrix_shape": list(source_rigidity.shape),
        "source_rigidity_matrix_numerical_rank": source_rank,
        "source_rigidity_matrix_right_nullity": source_nullity,
        "source_rigidity_matrix_nonrigid_condition_number": nonrigid_condition,
        "source_rigidity_matrix_smallest_singular_value": float(singular_values[-1]),
        "source_has_only_six_rigid_body_modes": source_nullity == 6,
        "identical_geometry_and_connectivity": identical_model,
    }


def compare_mat_file(mat_path: Path, *, level: int = 3) -> dict[str, Any]:
    raw = mat_path.read_bytes()
    data = loadmat(mat_path)
    required = {"coord", "conn", "fixity"}
    missing = required - data.keys()
    if missing:
        raise ValueError(f"MAT file lacks required variables: {sorted(missing)}")
    result = compare_geometry_arrays(
        data["coord"], data["conn"], data["fixity"], level=level
    )
    result["source_file"] = mat_path.name
    result["source_file_sha256"] = hashlib.sha256(raw).hexdigest()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mat_file", type=Path, help="local path to the authors' .mat file")
    parser.add_argument("--level", type=int, default=3)
    parser.add_argument("--output", type=Path, help="optional JSON output path")
    args = parser.parse_args()

    result = compare_mat_file(args.mat_file, level=args.level)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    print(rendered)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    return 0 if result["identical_geometry_and_connectivity"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
