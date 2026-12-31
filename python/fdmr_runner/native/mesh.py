"""Physical finite-element topology. Display polygons have no hydraulic role."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Water:
    depth_m: np.ndarray          # signed at nodes, includes the instantaneous level
    wet: np.ndarray              # finite and positive water column at each node
    edge_depth_m: np.ndarray     # cell x 3 edges, linear mean, only both endpoints wet
    fully_wet: np.ndarray        # conservative edit mask for whole triangles


@dataclass(frozen=True)
class Mesh:
    """Edges of triangle t walk its vertices counter-clockwise, in file order.

    normals[t, e] points into t in the local projected x/y plane. A boundary
    edge has neighbour -1. A listed mouth or shared edge is not automatically
    evidence of a two-way hydraulic solver. The published handoff controls it.
    """
    xy: np.ndarray
    depth_m: np.ndarray
    triangles: np.ndarray
    neighbours: np.ndarray
    normals: np.ndarray
    lengths_m: np.ndarray
    boundary: dict[str, tuple[tuple[int, int], ...]]

    @classmethod
    def from_geometry(cls, g: dict):
        xy = np.column_stack((g["x"], g["y"])).astype(float)
        depth = np.asarray(g["depth_m"], dtype=float)
        tri = np.asarray(g["triangles"])
        if (depth.ndim != 1 or xy.shape != (len(depth), 2)
                or not np.isfinite(xy).all() or not np.isfinite(depth).all()):
            raise ValueError("inconsistent mesh coordinates or bed")
        if (tri.ndim != 2 or tri.shape[1] != 3 or not len(tri) or tri.dtype.kind not in "iu"
                or tri.min() < 0 or tri.max() >= len(depth)):
            raise ValueError("invalid triangle nodes")
        vertices = xy[tri]
        edges = np.roll(vertices, -1, axis=1) - vertices
        cross = edges[:, 0, 0]*edges[:, 1, 1] - edges[:, 0, 1]*edges[:, 1, 0]
        if (cross <= 0).any():
            raise ValueError("degenerate or reversed triangle")
        lengths = np.linalg.norm(edges, axis=2)
        normals = np.stack((-edges[:, :, 1], edges[:, :, 0]), axis=2) / lengths[:, :, None]
        neighbours = np.full(tri.shape, -1, dtype=np.int32)
        use = {}
        for cell, nodes in enumerate(tri.tolist()):
            for side, a in enumerate(nodes):
                b = nodes[(side+1) % 3]
                if (a, b) in use:
                    raise ValueError("nonmanifold or duplicate triangle edge")
                use[a, b] = cell, side
                if (b, a) in use:
                    other, other_side = use[b, a]
                    neighbours[cell, side] = other
                    neighbours[other, other_side] = cell
        boundary, seen = {}, set()
        for label, pairs in g.get("edges", {}).items():
            found = []
            for a, b in pairs:
                edge = use.get((a, b), use.get((b, a)))
                if edge is None or neighbours[edge] != -1 or edge in seen:
                    raise ValueError("named interface is not a unique mesh boundary")
                found.append(edge)
                seen.add(edge)
            boundary[label] = tuple(found)
        for values in (xy, depth, tri, lengths, normals, neighbours):
            values.setflags(write=False)
        return cls(xy, depth, tri, neighbours, normals, lengths, boundary)

    def water(self, level: np.ndarray) -> Water:
        """Depth relative to the local model zero. Never infer a common datum.

        A shoreline crossing or absent endpoint has unknown edge support here.
        Dropping that edge from the wet set is distinct from assigning zero flux.
        """
        if level.shape != self.depth_m.shape:
            raise ValueError("level and mesh shapes differ")
        depth = self.depth_m + level
        wet = np.isfinite(depth) & (depth > 0)
        v = np.where(wet, depth, np.nan)[self.triangles]
        edges = (v + np.roll(v, -1, axis=1)) / 2
        return Water(depth, wet, edges, wet[self.triangles].all(axis=1))

    def interior_nodes(self, cells: np.ndarray) -> np.ndarray:
        """Only edit shared nodal fields when the entire incident fan is selected."""
        ids = np.asarray(cells)
        if ids.ndim != 1 or ids.dtype.kind not in "iu" or not ids.size or ids.min()<0 or ids.max()>=len(self.triangles):
            raise ValueError("invalid triangle selection")
        selected = np.zeros(len(self.triangles), dtype=bool)
        selected[ids] = True
        allowed = np.zeros(len(self.xy), dtype=bool)
        allowed[self.triangles[selected]] = True
        allowed[self.triangles[~selected]] = False
        return np.flatnonzero(allowed)

    def matching_edges(self, label: str, receiver: Mesh, reverse_label: str):
        """Map exact shared model edges in their common projected plane."""
        def keys(mesh, name):
            result = {}
            for cell, side in mesh.boundary.get(name, ()):
                pair = mesh.triangles[cell, [side, (side+1) % 3]]
                key = tuple(sorted(map(tuple, mesh.xy[pair])))
                if key in result:
                    raise ValueError("ambiguous coincident boundary edges")
                result[key] = cell, side
            return result
        a, b = keys(self, label), keys(receiver, reverse_label)
        return [(edge, b[key]) for key, edge in a.items() if key in b]
