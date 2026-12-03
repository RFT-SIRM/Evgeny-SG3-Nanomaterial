#!/usr/bin/env python3
"""Finite-radius E-SG3-T geometry and reduced-order axial-truss screening.

The graph recursion and regular-tetrahedron embedding mirror the public
RFT-QPU-Sierpinski SG3 implementation. The CAD solid is the Boolean union of
constant-radius cylinders and spherical node caps, clipped to the parent
regular tetrahedron. The stiffness screen is a separate pin-jointed axial-bar
model; it is not a continuum homogenization or a solid-shell FEM result.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


def build_sg3(level: int):
    """Return integer-barycentric vertices and sorted edges for SG3(level)."""
    if level < 1:
        raise ValueError("level must be >= 1")
    d = 3
    corners = [
        tuple(1 if k == i else 0 for k in range(d + 1))
        for i in range(d + 1)
    ]
    vertices = list(corners)
    edges = {
        (i, j) for i in range(d + 1) for j in range(i + 1, d + 1)
    }
    cells = [tuple(range(d + 1))]
    for step in range(1, level + 1):
        half = 2 ** (step - 1)
        new_vertices: list[tuple[int, ...]] = []
        index: dict[tuple[int, ...], int] = {}
        maps: list[dict[int, int]] = []
        for corner in range(d + 1):
            local_map: dict[int, int] = {}
            for old_i, q in enumerate(vertices):
                p = tuple(
                    q[k] + (half if k == corner else 0)
                    for k in range(d + 1)
                )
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

    expected_v = (4 ** (level + 1) + 4) // 2
    expected_e = 6 * 4**level
    if len(vertices) != expected_v or len(edges) != expected_e:
        raise ArithmeticError(
            f"SG3 count mismatch at level {level}: "
            f"V={len(vertices)} (expected {expected_v}), "
            f"E={len(edges)} (expected {expected_e})"
        )
    return vertices, sorted(edges)


def regular_tetrahedron() -> np.ndarray:
    """Unit-edge regular tetrahedron in Cartesian coordinates."""
    return np.array(
        [
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.5, math.sqrt(3.0) / 2.0, 0.0],
            [0.5, math.sqrt(3.0) / 6.0, math.sqrt(2.0 / 3.0)],
        ],
        dtype=float,
    )


def embed(vertices, level: int, outer_edge: float = 1.0) -> np.ndarray:
    """Embed barycentric coordinates in a regular tetrahedron of edge L."""
    bary = np.asarray(vertices, dtype=float) / float(2**level)
    # Keep the same matrix-product embedding as the existing rigidity audit;
    # the resulting coordinates are mathematically identical to the upstream
    # barycentric sum, while avoiding fragile OCC booleans at near-tangent faces.
    return outer_edge * (bary @ regular_tetrahedron())


def _point_segment_distance(point: np.ndarray,
                            start: np.ndarray,
                            end: np.ndarray) -> float:
    direction = end - start
    denom = float(direction @ direction)
    if denom == 0:
        return float(np.linalg.norm(point - start))
    t = float(np.clip(((point - start) @ direction) / denom, 0.0, 1.0))
    return float(np.linalg.norm(point - (start + t * direction)))


def _segment_segment_distance(p0: np.ndarray, p1: np.ndarray,
                              q0: np.ndarray, q1: np.ndarray) -> float:
    """Minimum Euclidean distance between two closed 3D line segments."""
    u, v, w = p1 - p0, q1 - q0, p0 - q0
    a, b, c = float(u @ u), float(u @ v), float(v @ v)
    d, e = float(u @ w), float(v @ w)
    denom = a * c - b * b
    if denom > 1e-14 * a * c:
        s = (b * e - c * d) / denom
        t = (a * e - b * d) / denom
        if 0.0 <= s <= 1.0 and 0.0 <= t <= 1.0:
            return float(np.linalg.norm((p0 + s * u) - (q0 + t * v)))
    return min(
        _point_segment_distance(p0, q0, q1),
        _point_segment_distance(p1, q0, q1),
        _point_segment_distance(q0, p0, p1),
        _point_segment_distance(q1, p0, p1),
    )


def clearance_report(points: np.ndarray,
                     edges: list[tuple[int, int]]) -> dict[str, Any]:
    """Find minimum nonincident edge, node-edge and nonadjacent-node gaps."""
    edge_lengths = np.array(
        [np.linalg.norm(points[a] - points[b]) for a, b in edges],
        dtype=float,
    )
    reference_length = float(np.median(edge_lengths))
    min_edge = (math.inf, None, None)
    for i, (a, b) in enumerate(edges):
        for c, d in edges[i + 1:]:
            if len({a, b, c, d}) < 4:
                continue
            distance = _segment_segment_distance(
                points[a], points[b], points[c], points[d]
            )
            if distance < min_edge[0]:
                min_edge = (distance, (a, b), (c, d))

    min_node_edge = (math.inf, None, None)
    for node in range(len(points)):
        for a, b in edges:
            if node in (a, b):
                continue
            distance = _point_segment_distance(points[node], points[a], points[b])
            if distance < min_node_edge[0]:
                min_node_edge = (distance, node, (a, b))

    adjacency = {tuple(sorted(edge)) for edge in edges}
    min_node_node = (math.inf, None, None)
    for a in range(len(points)):
        for b in range(a + 1, len(points)):
            if (a, b) in adjacency:
                continue
            distance = float(np.linalg.norm(points[a] - points[b]))
            if distance < min_node_node[0]:
                min_node_node = (distance, a, b)

    edge_gap_ratio = min_edge[0] / reference_length
    node_edge_ratio = min_node_edge[0] / reference_length
    node_node_ratio = min_node_node[0] / reference_length
    alpha_limits = [
        edge_gap_ratio / 2.0,
        node_edge_ratio / 2.0,
        node_node_ratio / 2.0,
    ]
    return {
        "reference_edge_length": reference_length,
        "minimum_nonincident_edge_axis_gap": min_edge[0],
        "minimum_nonincident_edge_axis_gap_over_edge_length": edge_gap_ratio,
        "closest_nonincident_edge_pair": [list(min_edge[1]), list(min_edge[2])],
        "minimum_nonincident_node_to_edge_gap_over_edge_length": node_edge_ratio,
        "closest_node_to_edge": {"node": min_node_edge[1],
                                 "edge": list(min_node_edge[2])},
        "minimum_nonadjacent_node_spacing_over_edge_length": node_node_ratio,
        "closest_nonadjacent_node_pair": [min_node_node[1], min_node_node[2]],
        "maximum_alpha_before_any_unintended_capsule_contact": min(alpha_limits),
        "selected_alpha": 0.05,
        "selected_alpha_fraction_of_contact_limit": 0.05 / min(alpha_limits),
    }


def truss_corner_stiffness(level: int, alpha: float = 0.05) -> dict[str, Any]:
    """Condense an axial-only pin-jointed truss to its four outer corners.

    Four corner displacements are prescribed by a homogeneous small-strain
    field; all other graph vertices are statically condensed. C/E is a
    dimensionless tetrahedral-element stiffness tensor, not a bulk periodic
    homogenized material tensor.
    """
    vertices, edges = build_sg3(level)
    points = embed(vertices, level)
    n = len(vertices)
    rigidity = np.zeros((len(edges), 3 * n), dtype=float)
    lengths = np.empty(len(edges), dtype=float)
    for row, (i, j) in enumerate(edges):
        delta = points[i] - points[j]
        length = float(np.linalg.norm(delta))
        direction = delta / length
        rigidity[row, 3 * i:3 * i + 3] = direction
        rigidity[row, 3 * j:3 * j + 3] = -direction
        lengths[row] = length

    # A_e = pi*(alpha*l_e)^2; k_e = E*A_e/l_e.
    # With outer edge L=1, K is normalized by E*L.
    axial_stiffness = math.pi * alpha**2 * lengths
    global_k = rigidity.T @ (axial_stiffness[:, None] * rigidity)

    scale = 2**level
    corner_ids = [
        vertices.index(tuple(scale if j == k else 0 for j in range(4)))
        for k in range(4)
    ]
    boundary_dofs = np.array(
        [3 * v + component for v in corner_ids for component in range(3)],
        dtype=int,
    )
    boundary_set = set(boundary_dofs.tolist())
    internal_dofs = np.array(
        [dof for dof in range(3 * n) if dof not in boundary_set],
        dtype=int,
    )

    kbb = global_k[np.ix_(boundary_dofs, boundary_dofs)]
    kbi = global_k[np.ix_(boundary_dofs, internal_dofs)]
    kib = global_k[np.ix_(internal_dofs, boundary_dofs)]
    kii = global_k[np.ix_(internal_dofs, internal_dofs)]
    internal_eigenvalues = np.linalg.eigvalsh((kii + kii.T) / 2.0)
    if internal_eigenvalues[0] <= 0:
        raise ArithmeticError("internal truss DOFs are not positive definite")
    condensed = kbb - kbi @ np.linalg.solve(kii, kib)

    # Engineering strain vector: [exx, eyy, ezz, gamma_yz, gamma_xz, gamma_xy].
    strain_to_corner_displacement = np.zeros((12, 6), dtype=float)
    for i, vertex_id in enumerate(corner_ids):
        x, y, z = points[vertex_id]
        strain_to_corner_displacement[3 * i:3 * i + 3, :] = [
            [x, 0, 0, 0, z / 2, y / 2],
            [0, y, 0, z / 2, 0, x / 2],
            [0, 0, z, y / 2, x / 2, 0],
        ]

    tetra_volume = math.sqrt(2.0) / 12.0
    c_over_e = (
        strain_to_corner_displacement.T
        @ condensed
        @ strain_to_corner_displacement
    ) / tetra_volume
    c_over_e = (c_over_e + c_over_e.T) / 2.0
    eigenvalues = np.linalg.eigvalsh(c_over_e)
    compliance = np.linalg.inv(c_over_e)
    young_over_e = [float(1.0 / compliance[i, i]) for i in range(3)]
    shear_over_e = [float(1.0 / compliance[i, i]) for i in range(3, 6)]
    poisson = {}
    for axial in range(3):
        for transverse in range(3):
            if axial != transverse:
                poisson[f"nu_{axial + 1}{transverse + 1}"] = float(
                    -compliance[transverse, axial] / compliance[axial, axial]
                )

    return {
        "model": "pin-jointed central-force axial bars; spherical nodes do not add bending stiffness",
        "boundary_condition": (
            "affine small-strain displacement imposed at four outer tetrahedron "
            "corners; all other graph vertices statically condensed"
        ),
        "alpha_radius_over_member_length": alpha,
        "corner_vertex_indices": corner_ids,
        "internal_dof_min_eigenvalue_over_E_L": float(internal_eigenvalues[0]),
        "C_over_E_engineering_voigt_order": [
            "exx", "eyy", "ezz", "gamma_yz", "gamma_xz", "gamma_xy"
        ],
        "C_over_E": c_over_e.tolist(),
        "C_over_E_eigenvalues": eigenvalues.tolist(),
        "Young_modulus_over_parent_solid_E_xyz": young_over_e,
        "shear_modulus_over_parent_solid_E_yz_xz_xy": shear_over_e,
        "Poisson_ratios": poisson,
        "stiffness_condition_number": float(eigenvalues[-1] / eigenvalues[0]),
    }


def hec_scale_for_feature(level: int,
                          alpha: float = 0.05,
                          minimum_feature_nm: float = 150.0,
                          hec_density_g_cm3: float = 4.95,
                          relative_density: float | None = None) -> dict[str, float]:
    """Scale the idealised model so its member diameter equals a target size."""
    outer_edge_um = minimum_feature_nm * 1e-3 * (2**level) / (2.0 * alpha)
    member_length_um = outer_edge_um / (2**level)
    result = {
        "target_member_diameter_nm": minimum_feature_nm,
        "outer_edge_um": outer_edge_um,
        "member_length_um": member_length_um,
        "member_radius_nm": minimum_feature_nm / 2.0,
        "node_diameter_nm": minimum_feature_nm,
    }
    if relative_density is not None:
        parent_volume_um3 = math.sqrt(2.0) / 12.0 * outer_edge_um**3
        solid_volume_um3 = relative_density * parent_volume_um3
        result["parent_tetrahedron_volume_um3"] = parent_volume_um3
        result["solid_volume_um3"] = solid_volume_um3
        # 1 g/cm^3 * 1 um^3 = 1 pg.
        result["estimated_mass_pg_at_literature_HEC_density"] = (
            hec_density_g_cm3 * solid_volume_um3
        )
    return result


def _make_tetrahedron_solid(cq, outer_edge_mm: float):
    base = regular_tetrahedron() * outer_edge_mm
    face_indices = [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]]
    faces = []
    for indices in face_indices:
        vertices = [cq.Vector(*base[i]) for i in indices]
        wire = cq.Wire.makePolygon(vertices + [vertices[0]], close=True)
        faces.append(cq.Face.makeFromWires(wire))
    return cq.Solid.makeSolid(cq.Shell.makeShell(faces))


def build_finite_radius_solid(level: int,
                              alpha: float = 0.05,
                              outer_edge_mm: float = 1.0):
    """Create clipped cylinder-plus-spherical-node solid using CadQuery/OCC."""
    try:
        import cadquery as cq
    except ImportError as exc:
        raise RuntimeError(
            "CAD generation requires CadQuery; install research/sg3_geometry/requirements-cad.txt"
        ) from exc

    vertices, edges = build_sg3(level)
    points = embed(vertices, level, outer_edge_mm)
    lengths = [float(np.linalg.norm(points[i] - points[j])) for i, j in edges]
    radius = alpha * lengths[0]
    primitives = []
    for (i, j), length in zip(edges, lengths):
        direction = (points[j] - points[i]) / length
        primitives.append(
            cq.Solid.makeCylinder(
                radius, length, cq.Vector(*points[i]), cq.Vector(*direction)
            )
        )
    for point in points:
        primitives.append(
            cq.Solid.makeSphere(
                radius, cq.Vector(*point),
                angleDegrees1=-90, angleDegrees2=90
            )
        )
    network = primitives[0].fuse(*primitives[1:])
    envelope = _make_tetrahedron_solid(cq, outer_edge_mm)
    clipped = network.intersect(envelope)
    if not clipped.isValid() or len(clipped.Solids()) != 1:
        raise ArithmeticError(
            f"CAD solid invalid or disconnected at level {level}"
        )
    return clipped, envelope


def render_projection_svg(levels=(1, 2, 3),
                          alpha: float = 0.05,
                          out_path: Path | None = None) -> str:
    """Create a compact isometric schematic of the finite-radius SG3 graphs."""
    width, panel_w, panel_h = 1120, 340, 360
    height = 430
    view = np.array([1.0, -1.0, 1.0])
    view /= np.linalg.norm(view)
    up_ref = np.array([0.0, 0.0, 1.0])
    right = np.cross(up_ref, view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="560" y="34" text-anchor="middle" font-family="Arial" font-size="24" font-weight="700" fill="#172b4d">E-SG3-T finite-radius geometry</text>',
        '<text x="560" y="59" text-anchor="middle" font-family="Arial" font-size="13" fill="#52627a">isometric projections • circular struts • spherical nodes • alpha = 0.05</text>',
    ]
    for panel, level in enumerate(levels):
        vertices, edges = build_sg3(level)
        points = embed(vertices, level)
        projected = np.column_stack((points @ right, points @ up, points @ view))
        mins = projected[:, :2].min(axis=0)
        maxs = projected[:, :2].max(axis=0)
        center = (mins + maxs) / 2.0
        span = max(maxs - mins)
        scale = 220.0 / span
        x0 = panel * panel_w + 170.0
        y0 = 230.0
        xy = np.column_stack((
            x0 + (projected[:, 0] - center[0]) * scale,
            y0 - (projected[:, 1] - center[1]) * scale,
        ))
        edge_length = 1.0 / (2**level)
        stroke = max(1.2, 2.0 * alpha * edge_length * scale)
        node_radius = max(1.0, alpha * edge_length * scale)
        parts.append(f'<g id="level-{level}">')
        parts.append(
            f'<text x="{x0}" y="95" text-anchor="middle" font-family="Arial" '
            f'font-size="21" font-weight="700" fill="#172b4d">Level {level}</text>'
        )
        parts.append(
            f'<text x="{x0}" y="117" text-anchor="middle" font-family="Arial" '
            f'font-size="13" fill="#52627a">V={len(vertices)} • E={len(edges)} • d/Ledge=0.10</text>'
        )
        for a, b in sorted(edges, key=lambda edge: (projected[edge[0], 2] + projected[edge[1], 2]) / 2):
            xa, ya = xy[a]
            xb, yb = xy[b]
            parts.append(
                f'<line x1="{xa:.3f}" y1="{ya:.3f}" x2="{xb:.3f}" y2="{yb:.3f}" '
                f'stroke="#355c7d" stroke-width="{stroke:.3f}" stroke-linecap="round"/>'
            )
        for idx in np.argsort(projected[:, 2]):
            x, y = xy[idx]
            parts.append(
                f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{node_radius:.3f}" '
                'fill="#d8e6ef" stroke="#23425d" stroke-width="0.8"/>'
            )
        parts.append('</g>')
    parts.extend([
        '<text x="560" y="405" text-anchor="middle" font-family="Arial" font-size="12" fill="#52627a">Schematic projection; STEP solids define clipped CAD geometry. Outer edge L is normalised.</text>',
        '</svg>',
    ])
    svg = "\n".join(parts)
    if out_path is not None:
        out_path.write_text(svg, encoding="utf-8")
    return svg


def run_study(out_dir: Path,
              levels=(1, 2, 3),
              alpha: float = 0.05,
              outer_edge_mm: float = 1.0,
              minimum_feature_nm: float = 150.0) -> dict[str, Any]:
    """Run topology, clearance, axial-truss and optional exact-CAD screens."""
    out_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Any] = {
        "title": "E-SG3-T finite-radius geometry and axial-truss screening",
        "status": "parameterised reference geometry; not a validated material or continuum FEM",
        "source_geometry": "recursive SG3 graph; unit-edge regular tetrahedron embedding",
        "assumptions": {
            "outer_edge_in_cad_files_mm": outer_edge_mm,
            "strut_radius_over_member_length_alpha": alpha,
            "strut_diameter_over_member_length": 2.0 * alpha,
            "node_geometry": "spherical node caps with radius equal to strut radius",
            "outer_boundary": "Boolean intersection with the parent regular tetrahedron",
            "truss_model": "pin-jointed, central-force axial members; no bending, torsion, buckling or damage",
            "material_properties": "no elastic modulus, strength or failure law assigned",
            "density_interpretation": (
                "exact CAD union volume divided by parent tetrahedron volume "
                "for the stated cylinder+sphere geometry"
            ),
        },
        "levels": [],
        "literature_scale_scenario": {
            "reference": "Jiang et al., Science Advances 11, eadw6632 (2025)",
            "reported_feature_size_nm": minimum_feature_nm,
            "reported_bulk_HEC_density_g_cm3": 4.95,
            "warning": (
                "Scale matching only. The published HEC result does not validate "
                "E-SG3 manufacturability or transfer its mechanical performance."
            ),
            "levels": [],
        },
    }

    for level in levels:
        vertices, edges = build_sg3(level)
        points = embed(vertices, level)
        lengths = np.array(
            [np.linalg.norm(points[a] - points[b]) for a, b in edges]
        )
        clearance = clearance_report(points, edges)
        truss = truss_corner_stiffness(level, alpha)
        row: dict[str, Any] = {
            "level": level,
            "vertices": len(vertices),
            "members": len(edges),
            "member_length_over_outer_edge": float(np.mean(lengths)),
            "min_member_length_over_outer_edge": float(np.min(lengths)),
            "max_member_length_over_outer_edge": float(np.max(lengths)),
            "clearance": clearance,
            "pin_jointed_truss": truss,
        }

        hec = hec_scale_for_feature(
            level, alpha, minimum_feature_nm, 4.95
        )
        row["literature_feature_scale_scenario"] = hec
        results["literature_scale_scenario"]["levels"].append(
            {"level": level, **hec}
        )

        try:
            solid, envelope = build_finite_radius_solid(
                level, alpha, outer_edge_mm
            )
            step_path = out_dir / f"e_sg3_t_level{level}_L{outer_edge_mm:g}mm.step"
            stl_path = out_dir / f"e_sg3_t_level{level}_L{outer_edge_mm:g}mm.stl"
            import cadquery as cq
            import trimesh

            cq.exporters.export(solid, str(step_path), exportType="STEP", unit="MM")
            cq.exporters.export(
                solid, str(stl_path), exportType="STL",
                tolerance=outer_edge_mm * 1e-4,
                angularTolerance=0.05, unit="MM"
            )
            step_reload = cq.importers.importStep(str(step_path)).val()
            mesh = trimesh.load(str(stl_path), force="mesh")
            solid_volume = float(solid.Volume())
            envelope_volume = float(envelope.Volume())
            cad_row = {
                "solid_valid": bool(solid.isValid()),
                "solid_count": len(solid.Solids()),
                "solid_volume_mm3": solid_volume,
                "parent_tetrahedron_volume_mm3": envelope_volume,
                "relative_density": solid_volume / envelope_volume,
                "surface_area_mm2": float(solid.Area()),
                "step_reimport_volume_relative_error": (
                    abs(float(step_reload.Volume()) - solid_volume) / solid_volume
                ),
                "stl_mesh_volume_relative_error": (
                    abs(abs(float(mesh.volume)) - solid_volume) / solid_volume
                ),
                "stl_mesh_watertight": bool(mesh.is_watertight),
                "stl_vertex_count": int(len(mesh.vertices)),
                "stl_face_count": int(len(mesh.faces)),
                "step_file": step_path.name,
                "stl_file": stl_path.name,
                "step_bytes": step_path.stat().st_size,
                "stl_bytes": stl_path.stat().st_size,
            }
            if not mesh.is_watertight:
                raise ArithmeticError(f"STL is not watertight at level {level}")
            if cad_row["step_reimport_volume_relative_error"] > 1e-3:
                raise ArithmeticError(f"STEP round-trip volume mismatch at level {level}")
            if cad_row["stl_mesh_volume_relative_error"] > 1e-3:
                raise ArithmeticError(f"STL mesh volume mismatch at level {level}")
            row["cad"] = cad_row
            row["literature_feature_scale_scenario"] = hec_scale_for_feature(
                level, alpha, minimum_feature_nm, 4.95,
                cad_row["relative_density"]
            )
            results["literature_scale_scenario"]["levels"][-1] = {
                "level": level, **row["literature_feature_scale_scenario"]
            }
        except RuntimeError:
            row["cad"] = {
                "status": "NOT GENERATED",
                "reason": "Install CadQuery and trimesh to export STEP/STL solids."
            }
        results["levels"].append(row)

    render_projection_svg(levels, alpha, out_dir / "sg3_finite_radius_projection.svg")
    (out_dir / "results.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path,
                        default=Path(__file__).parent)
    parser.add_argument("--levels", type=int, nargs="+", default=[1, 2, 3])
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--outer-edge-mm", type=float, default=1.0)
    parser.add_argument("--minimum-feature-nm", type=float, default=150.0)
    args = parser.parse_args()
    result = run_study(
        args.out_dir, tuple(args.levels), args.alpha,
        args.outer_edge_mm, args.minimum_feature_nm
    )
    for row in result["levels"]:
        cad = row.get("cad", {})
        print(
            f"m={row['level']}: V={row['vertices']}, E={row['members']}, "
            f"relative_density={cad.get('relative_density', float('nan')):.8f}, "
            f"STEP round-trip error={cad.get('step_reimport_volume_relative_error', float('nan')):.2e}, "
            f"STL watertight={cad.get('stl_mesh_watertight', False)}"
        )
    print(f"Wrote {args.out_dir / 'results.json'}")


if __name__ == "__main__":
    main()
