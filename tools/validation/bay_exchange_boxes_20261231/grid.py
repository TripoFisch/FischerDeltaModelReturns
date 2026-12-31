"""Connected bathymetric station patches and exact affine wet-column quadrature."""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
from scipy.spatial import cKDTree

from fdmr_runner.native import Cycle


HOUR = 3600
DAY = 24*HOUR
RADII = (5000, 3000, 8000)


def check(test, why):
    if not test:
        raise ValueError(why)


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat()


def clock(text):
    return int(datetime.fromisoformat(text).timestamp())


def save(file, payload):
    with file.open("x") as f:
        json.dump(payload, f, indent=2, allow_nan=False)
        f.write("\n")


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def db(path):
    return sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)


def cycle(base):
    path = base/"native-cycle/versions/ours"
    meta = json.loads((path/"index.json").read_bytes())
    bay = next(k for k in meta["reaches"] if k["id"] == "bay")
    return Cycle(path).reaches["bay"], meta, bay


def stations(base, issue):
    links = {}
    c = db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")
    try:
        for site, source, field, node, name in c.execute(
                "SELECT DISTINCT q.site,q.source,q.field,q.element,q.name FROM predictions p "
                "JOIN points q ON q.id=p.point WHERE p.cycle=? AND p.kind='live' AND q.reach='bay' "
                "AND q.field IN ('temperature','salinity') ORDER BY q.site,q.field", (issue,)):
            spec = links.setdefault(site, dict(node=node, source=source, name=name, fields=[]))
            check((spec["node"], spec["source"]) == (node, source), "ambiguous gauge")
            spec["fields"].append(field)
    finally:
        c.close()
    check(links, "no assignments for this cycle")
    return links


def archive(base, reach):
    path = base/"mesh-history/bay/sf-bay-delta"
    with np.load(path/"mesh.npz") as mesh:
        pts = np.column_stack([mesh["x"], mesh["y"]])
        distance, order = cKDTree(pts).query(reach.mesh.xy)
        gap = np.max(np.abs(mesh["depth"][order]-reach.mesh.depth_m))
        check(np.max(distance) < 1. and gap < .01 and len(np.unique(order)) == len(order),
              f"geometry mismatch {np.max(distance)} {gap}")
    return path/"archive", order


def partition(areas, depth):
    """Two contiguous depth classes in log depth. No water-quality input."""
    order = np.argsort(depth)
    values = np.log(depth[order])
    w = areas[order]
    w0 = np.cumsum(w)[:-1]
    w1 = w.sum()-w0
    wx0 = np.cumsum(w*values)[:-1]
    wx1 = (w*values).sum()-wx0
    score = (wx0/w0-wx1/w1)**2 * w0*w1
    legal = (np.diff(values) > 0) & (np.minimum(w0, w1) >= .05*w.sum())
    check(np.any(legal), "no depth separation")
    at = np.argmax(np.where(legal, score, -np.inf))
    split = float(np.exp(.5*(values[at]+values[at+1])))
    return split, (depth > split).astype(int)


def wet_weights(h, area):
    """Integral of each nodal basis times max(h,0) on a P1 triangle.

    The only mixed cases have one corner on its own side of the waterline.
    Integrate that similar triangle, or remove its signed integral from the whole.
    H has shape [time, triangle, node] with three nodes per triangle.
    """
    n = (h > 0).sum(axis=-1)
    weights = (h.sum(axis=-1, keepdims=True)+h)/12
    weights[n == 0] = 0.
    weights[n == 1] = 0.
    for i in range(3):
        mixed = ((n == 1) & (h[:, :, i] > 0)) | ((n == 2) & (h[:, :, i] < 0))
        if not mixed.any():
            continue
        k, j = (i+1) % 3, (i+2) % 3
        x = h[:, :, i][mixed]
        a = x/(x-h[:, :, k][mixed])
        b = x/(x-h[:, :, j][mixed])
        scale = np.abs(x)*a*b/12
        weights[:, :, i][mixed] += (4-a-b)*scale
        weights[:, :, k][mixed] += a*scale
        weights[:, :, j][mixed] += b*scale
    check(weights.min() > -1.e-9, "negative basis volume")
    return weights*area[None, :, None]


def interval(pair):
    """Subinterval in [0,1] on which a linearly varying field is positive."""
    a, b = pair[:, :, 0], pair[:, :, 1]
    cross = np.divide(a, a-b, out=np.zeros_like(a), where=a != b)
    return np.where(a > 0, 0., np.where(b > 0, cross, 1.)), np.where(
        b > 0, 1., np.where(a > 0, cross, 0.))


def endpoints(pair, left, right):
    a = pair[:, :, 0]
    delta = pair[:, :, 1]-a
    return a+left*delta, a+right*delta


def section(h, v, lengths):
    """Endpoint wet-area weights plus opposite signed transports on each segment."""
    lo, hi = interval(h)
    h0, h1 = endpoints(h, lo, hi)
    width = lengths*np.maximum(hi-lo, 0.)
    total = width*(h0+h1)*.5
    w1 = width*(h0*(2*lo+hi)+h1*(lo+2*hi))/6
    flows = []
    for velocity in (v, -v):
        a, b = interval(velocity)
        left = np.maximum(lo, a)
        right = np.minimum(hi, b)
        x, y = endpoints(h, left, right)
        u, w = endpoints(velocity, left, right)
        q = lengths*np.maximum(right-left, 0.)*(x*(2*u+w)+y*(u+2*w))/6
        check(np.min(q) >= -1.e-9, "negative half-flow")
        flows.append(np.maximum(0., q))
    return np.stack([total-w1, w1], axis=-1), np.stack(flows, axis=-1)


@dataclass
class Patch:
    node: int
    radius: int
    triangle: np.ndarray
    area: np.ndarray
    box: np.ndarray
    split: float
    gauge: int
    face: np.ndarray
    normal: np.ndarray
    length: np.ndarray
    group: np.ndarray
    depth: np.ndarray

    @classmethod
    def connected(cls, mesh, node, radius):
        """Keep centre-connected triangles. No jumps across mapped land."""
        tri, xy = mesh.triangles, mesh.xy
        centers = xy[tri].mean(axis=1)
        eligible = np.linalg.norm(centers-xy[node], axis=1) <= radius
        eligible &= mesh.depth_m[tri].mean(axis=1) > 0
        seed = np.flatnonzero((tri == node).any(axis=1) & eligible)
        check(len(seed), "isolated gauge")
        todo = [int(seed[0])]
        keep = np.zeros(len(tri), bool)
        while todo:
            i = todo.pop()
            if keep[i]:
                continue
            keep[i] = True
            todo.extend(j for j in mesh.neighbours[i] if j >= 0 and eligible[j] and not keep[j])
        use = np.flatnonzero(keep)
        xy0, xy1, xy2 = xy[tri[use]].transpose(1, 0, 2)
        a, b = xy1-xy0, xy2-xy0
        area = .5*np.abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0])
        depth = mesh.depth_m[tri[use]].mean(axis=1)
        split, box = partition(area, depth)
        loc = int(mesh.depth_m[node] > split)
        tags = np.full(len(tri), -1)
        tags[use] = box
        ii, jj = np.where(keep[:, None] & (mesh.neighbours >= 0))
        other = tags[mesh.neighbours[ii, jj]]
        # Group 0 points from channel to shoal. Groups 1 and 2 point into each box.
        group = np.where(other < 0, tags[ii]+1, np.where((tags[ii] == 0) & (other == 1), 0, -1))
        valid = group >= 0
        ii, jj = ii[valid], jj[valid]
        edges = np.column_stack([tri[ii, jj], tri[ii, (jj+1) % 3]])
        return cls(int(node), radius, tri[use], area, box, split, loc, edges,
                   mesh.normals[ii, jj], mesh.lengths_m[ii, jj], group[valid], mesh.depth_m)

    def report(self):
        area = np.bincount(self.box, weights=self.area)
        volume = np.bincount(self.box, weights=self.area*self.depth[self.triangle].mean(axis=1))
        mean = volume/area
        lengths = np.bincount(self.group, weights=self.length, minlength=3)
        return dict(triangles=len(self.area), class_at_site=self.gauge, split=self.split,
                    area_m2=area.tolist(), volume_at_rest_m3=volume.tolist(), depth_m=mean.tolist(),
                    ratio=float(mean[1]/mean[0]), face_length_m=lengths.tolist(),
                    usable=bool(mean[1] >= 1.5*mean[0] and lengths[0] > 0 and lengths[2] > 0))

    def volumes(self, total_depth, quality=None):
        weights = wet_weights(total_depth[:, self.triangle], self.area)
        volume, concentration = [], []
        for j in range(2):
            selected = self.box == j
            w = weights[:, selected, :]
            vol = w.sum(axis=(1, 2))
            volume.append(vol)
            check(np.min(vol) > 0, "dry reservoir")
            if quality is not None:
                values = quality[:, self.triangle[selected]]
                concentration.append((w[..., None]*values).sum(axis=(1, 2))/vol[:, None])
        return np.stack(volume, axis=1), np.stack(concentration, axis=1) if concentration else None

    def sections(self, total_depth, velocity, quality=None):
        normal = np.einsum("teij,ej->tei", velocity[:, self.face], self.normal)
        weights, streams = section(total_depth[:, self.face], normal, self.length)
        areas, flow, concentrations = [], [], []
        for j in range(3):
            selected = self.group == j
            w = weights[:, selected, :]
            area = w.sum(axis=(1, 2))
            areas.append(area)
            flow.append(streams[:, selected, :].sum(axis=1))
            if j and quality is not None:
                mass = (w[..., None]*quality[:, self.face[selected]]).sum(axis=(1, 2))
                concentrations.append(np.divide(mass, area[:, None], out=np.full_like(mass, np.nan),
                                                where=area[:, None] > 0))
        concentration = np.stack(concentrations, axis=1) if concentrations else None
        return np.stack(areas, axis=1), np.stack(flow, axis=1), concentration


def inspect(base):
    reach, meta, bay = cycle(base)
    assignments = stations(base, clock(meta["cycle"]))
    t = clock(bay["now"])
    report = {}
    for field in ("flow", "quality"):
        f = reach.read(t, field)
        report[field] = {k:[list(v.shape), int(np.isfinite(v).sum())] for k,v in f.fields.items()}
    for site, spec in assignments.items():
        report[site] = {r:Patch.connected(reach.mesh, spec["node"], r).report() for r in RADII}
    _ = archive(base, reach)
    return report


if __name__ == "__main__":
    base, private = map(Path, sys.argv[1:3])
    observation = inspect(base)
    save(private/"grid.json", observation)
    print(observation["SCQC1"][5000])
