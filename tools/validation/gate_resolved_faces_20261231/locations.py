"""Trace the registered diagnostic failures to the support, without retuning them."""

import numpy as np
from audit import save, stat
from bounds import boundary, shape, traces
from check_bounds import projected
from dual import recover, topology
from pyproj import Transformer
from receipt_grid import origin, parser, verify
from resolved import gate_height
from scipy.spatial import cKDTree
from speed import convention
from support_grid import build
from transit import aperture, frames


def test(a, data):
    o, s, _v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    shore = boundary(a, t)
    _, c, z = convention(a, t)
    grid = Transformer.from_crs(26942, 4269, always_xy=True)
    sea = cKDTree(t.mid[shore.sea])
    bank = cKDTree(t.mid[shore.bank])
    upstream = cKDTree(t.mid[shore.upstream])

    def position(point):
        lon, lat = grid.transform(*point)
        return {
            "lon": float(lon),
            "lat": float(lat),
            "sea_midpoint_m": float(sea.query(point)[0]),
            "probable_bank_midpoint_m": float(bank.query(point)[0]),
            "upstream_midpoint_m": float(upstream.query(point)[0]),
        }

    depth, _ = gate_height(data, o, s)
    records = {}
    for i in (156, 632, 18159, 4374, 5178, 11684):
        cells = o.B[:, i].nonzero()[0]
        here = position(o.points[i].mean(0))
        bed = data.fine.bed[s.nodes[s.edge == i]]
        records[str(i)] = dict(
            **here,
            length_m=float(o.L[i]),
            segment_count=int((s.edge == i).sum()),
            bed_range_m=[float(bed.min()), float(bed.max())],
            mean_depth_m=float(depth[i]),
            attached_cells=cells.tolist(),
            full=valid[cells].tolist(),
        )
    failures = []
    raw_max = 0.0
    source = None
    sea_raw = []
    for index, original in enumerate(frames(a, data)):
        r = projected(original, c, z)
        h = data.fine.bed + r.z
        q = recover(t, h, r.velocity, "linear")
        tr = traces(t, h, r.velocity)
        bad = tr.agreed & (q.r[tr.i] * tr.mean < 0) & (abs(q.r[tr.i]) > 0.10 * tr.area)
        failures.extend(tr.i[bad].tolist())
        limited, _ = shape(t, q, tr, "limiter")
        diff = abs(limited.r[tr.i] - tr.own) / tr.area
        item = np.argmax(diff)
        i = tr.i[item]
        if diff[item] > raw_max:
            raw_max = float(diff[item])
            source = dict(
                **position((t.points[i] + t.mid[i]) * 0.5),
                hour=index,
                edge=int(i),
                change_m_s=raw_max,
                local_m_s=float(tr.own[item] / tr.area[item]),
                neighbor_m_s=float(tr.other[item] / tr.area[item]),
                limited_m_s=float(limited.r[i] / tr.area[item]),
                both_supported=bool(tr.agreed[item]),
            )
        area = aperture(data, s, o, r)
        sea_raw.append(float(area[o.gate].sum()))
    ix = np.array(failures, int)
    p = (t.points[ix] + t.mid[ix]) * 0.5
    return {
        "active_failures": len(ix),
        "unique": len(np.unique(ix)),
        "distance_to_sea_midpoint_m": stat(sea.query(p)[0]),
        "distance_to_probable_bank_midpoint_m": stat(bank.query(p)[0]),
        "near_sea_500m": int(np.sum(sea.query(p)[0] < 500)),
        "near_bank_500m": int(np.sum(bank.query(p)[0] < 500)),
        "peak_half_edge": source,
        "coarse": records,
        "gate_aperture_m2": stat(np.array(sea_raw)),
    }


if __name__ == "__main__":
    a = parser().parse_args()
    data = origin(a)
    verify(a, data)
    save(a.out, test(a, data))
