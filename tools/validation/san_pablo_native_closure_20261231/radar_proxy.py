"""Forward surface proxy for one locked NDBC point and its spatial sensitivity."""
import numpy as np
from closure import require
from sources import digest
from support import locate

GRID = "hfradar_hfradar_uswc_2km.ndbc_ncss-b5555418fecb.npz"
DATASET = "hfradar_uswc_2km"
CENTER = np.array([-122.44771575927734, 37.909481048583984])
RADIUS = 3000.


def target(path):
    """Do not recompute the observing site on future files."""
    with np.load(path, allow_pickle=False) as grid:
        require(str(grid["dataset"]) == DATASET and str(grid["provider"]) == "ndbc_ncss",
                "wrong radar source")
        row = np.flatnonzero(grid["lat"] == CENTER[1])
        col = np.flatnonzero(grid["lon"] == CENTER[0])
        require(len(row) == len(col) == 1, "radar position changed")
        return int(row[0]), int(col[0])


def quadrature():
    """Four equal-area children per triangle, repeated three times."""
    children = np.eye(3)[None, :, :]
    for _ in range(3):
        a, b, c = children.transpose(1, 0, 2)
        u, v, w = .5*(a+b), .5*(b+c), .5*(c+a)
        children = np.concatenate([np.stack(t, axis=1) for t in
                                   ((a, u, w), (u, b, v), (w, v, c), (u, v, w))])
    return children.mean(axis=1)


class Footprint:
    def __init__(self, reach, p):
        g = reach.geometry
        tri = reach.mesh.triangles
        ll = np.column_stack((g["lon"], g["lat"]))[tri]
        at = locate(ll, CENTER[None, :])[0]
        require(at >= 0 and at in p.cells, "surface target lost")
        B = np.column_stack((ll[at], np.ones(3))).T
        bary = np.linalg.solve(B, np.r_[CENTER, 1.])
        xy = reach.mesh.xy[tri]
        center = bary @ xy[at]
        lower, upper = xy.min(axis=1), xy.max(axis=1)
        candidates = np.flatnonzero(((lower <= center+RADIUS) & (upper >= center-RADIUS)).all(axis=1))
        samples = quadrature()
        coords = np.einsum("ki,nij->nkj", samples, xy[candidates])
        hits, offsets = np.where(np.linalg.norm(coords-center, axis=2) <= RADIUS)
        cells = candidates[hits]
        a, b, c = xy[cells].transpose(1, 0, 2)
        area = .5*((b-a)[:, 0]*(c-a)[:, 1] - (b-a)[:, 1]*(c-a)[:, 0])
        require((area > 0).all(), "invalid orientation")
        lookup = np.full(len(tri), -1)
        lookup[p.cells] = np.arange(len(p.cells))
        self.global_cells = np.r_[at, cells]
        self.local_cells = lookup[self.global_cells]
        self.indices = tri[self.global_cells]
        self.weights = np.vstack((bary, samples[offsets]))
        self.area = np.r_[0., area/len(samples)]
        self.bed = reach.mesh.depth_m
        self.support = dict(central_cell=int(at), samples=len(cells),
                            patch_fraction=float(self.area[self.local_cells >= 0].sum()/self.area.sum()),
                            modelled_area_m2=float(self.area.sum()), cells=len(np.unique(cells)),
                            radius_m=RADIUS)

    def sample(self, views, level, transports):
        """Identical wet support and quadrature for every candidate and control."""
        height = self.bed + level
        depth = (height[self.indices]*self.weights).sum(axis=1)
        if not np.isfinite(depth).all():
            return dict(available=False, reason="missing level")
        wet = depth >= .1
        if not wet[0] or self.area[wet].sum() <= 0:
            return dict(available=False, reason="dry support")
        carrier = np.einsum("ij,ijk->ik", self.weights, views[self.indices])
        if not np.isfinite(carrier[wet]).all():
            return dict(available=False, reason="missing velocity")
        result = {}
        changed = (self.local_cells >= 0) & wet
        for arm, flux in {"carrier": None, **transports}.items():
            value = carrier.copy()
            if flux is not None:
                value[changed] += flux[self.local_cells[changed]]/depth[changed, None]
            result[arm] = dict(point=value[0].tolist(),
                               area=np.average(value[wet], weights=self.area[wet], axis=0).tolist())
        return dict(available=True, wet_area_m2=float(self.area[wet].sum()), forecast=result)


def predict(reach, p, fields, psi, times, grid):
    geo = Footprint(reach, p)
    y, x = target(grid / GRID)
    rows = []
    fingerprints = {}
    require(reach.entry["views"]["names"] == ["surface", "bed"] and
            reach.entry["views"]["surface_m"] == 2., "unexpected surface layer")
    for (kind, day), data in reach.days.items():
        if kind != "views" or not set(data.layout.times).intersection(times):
            continue
        current = reach.days["flow", day]
        for item in (current, data):
            fingerprints[item.path.name] = digest(item.path)
        raw, uv = current.path.read_bytes(), data.path.read_bytes()
        flow_times = list(current.layout.times)
        for i, t in enumerate(data.layout.times):
            hour = np.flatnonzero(t == times)
            if not len(hour):
                continue
            k = hour[0]
            level = current.layout.frame(raw, flow_times.index(t))["level"][0]
            view = data.layout.frame(uv, i)
            surface = np.column_stack((view["u"][0], view["v"][0]))
            transport = {name: p.recover(values[k])[1] for name, values in psi.items()}
            rows.append(dict(time=int(t), **geo.sample(surface, level, transport)))
    rows.sort(key=lambda item: item["time"])
    require(len(rows) == 20 and [row["time"] for row in rows] == list(times[:20]),
            "different view support")
    return dict(position=CENTER.tolist(), row=y, column=x, dataset=DATASET,
                provider="ndbc_ncss", proxy="top 2 m plus barotropic perturbation",
                spatial=geo.support, sources=fingerprints, hours=rows)
