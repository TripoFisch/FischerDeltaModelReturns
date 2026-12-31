"""Diagnose the historical Delta-to-Bay exchange correction without writing any input."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys

import fdmr_py
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from fdmr_plugins.fvcom import correct
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals
from fdmr_runner import exchange

DAY = 86400
REGION = Path("regions/sf-bay-delta")


def stamp(t):
    return datetime.fromtimestamp(int(t), timezone.utc).isoformat()


def summaries(arr):
    x = np.asarray(arr, float)
    return dict(mean=float(x.mean()), sd=float(x.std()), rms=float(np.sqrt(np.mean(x * x))),
                p05=float(np.percentile(x, 5)), p95=float(np.percentile(x, 95)))


def load_inputs(root, issue):
    """Reconstruct the historical window and interpolation policy from the published geometry."""
    cfg = exchange.load(REGION)
    ac = cfg["age"]
    work = root / "bay/sf-bay-delta"
    m = exchange.Mesh(work / "published" / issue, "bay")
    first = fdmr_py.read_field_file(str(sorted(m.days)[0]))[5]
    step = int(ac["archive_step_h"] * 3600)
    gap = int(ac["max_gap_h"] * 3600)
    t0 = first - int(ac["record_days"] * DAY)
    files = {int(datetime.strptime(f.stem, "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()): f
             for f in (work / "archive").glob("*.npz")}
    have = np.array(sorted(t for t in files if t0 <= t < first))
    breaks, = np.where(np.diff(have) > gap)
    held = have[breaks[-1] + 1:] if len(breaks) else have
    grid = np.arange(-(-held[0] // step) * step, first, step)
    if first - held[-1] > gap or held[-1] < grid[-1]:
        raise ValueError("unsupported trailing archive gap")
    with np.load(work / "mesh.npz") as source:
        nodes, weights, how = exchange.archive_weights(source["x"], source["y"], source["tri"],
                                                       m.x, m.y)
        source_depth = (source["depth"][nodes] * weights).sum(1)
        near = np.hypot(source["x"][nodes[:, 0]] - m.x, source["y"][nodes[:, 0]] - m.y)
    k = np.unique(m.edges["delta"])
    f = {key: np.empty((len(grid), len(m.x)), np.float32) for key in ("u", "v", "level")}
    cache = {}
    for i, t in enumerate(grid):
        j = np.searchsorted(held, t)
        a, b = (t, t) if t == held[j] else (held[j-1], held[j])
        for h in {a, b}:
            if h not in cache:
                with np.load(files[h]) as z:
                    cache[h] = {key: (z[key].astype(float)[nodes] * weights).sum(1).astype(np.float32)
                                for key in f}
        w = (t - a) / (b - a) if a < b else 0
        for key in f:
            f[key][i] = (1 - w) * cache[a][key] + w * cache[b][key]
        cache = {t: v for t, v in cache.items() if t >= b}
    spec = cfg["drivers"]["outflow"]
    url = (root / "store/fdmr.sqlite").resolve().as_uri() + "?immutable=1&mode=ro"
    db = sqlite3.connect(url, uri=True)
    rows = db.execute("""SELECT t,value,unit FROM obs JOIN series ON series_id=series.id
                      WHERE source=? AND site=? AND parameter=? AND value IS NOT NULL
                      AND t BETWEEN ? AND ? ORDER BY t""",
                      (spec["source"], spec["site"], spec["parameter"], t0 - 2*DAY, first + 2*DAY)).fetchall()
    db.close()
    times, values = np.asarray([r[:2] for r in rows]).T
    times = times + DAY / 2
    obs = np.interp(grid, times, values)
    adjacent = np.searchsorted(times, grid).clip(1, len(times)-1)
    covered = (times[0] <= grid) & (grid <= times[-1]) & (times[adjacent] - times[adjacent-1] <= DAY)
    direct = np.isin(grid, held)
    support = dict(issue=issue, start=stamp(grid[0]), end=stamp(grid[-1]), step_s=step,
                   archive_frames=len(held), grid_frames=len(grid), interpolated=int((~direct).sum()),
                   max_file_gap_h=float(np.diff(held).max()/3600), archive_nodes=how,
                   join_nodes=len(k), join_vertices_same=int(np.sum(near[k] <= 0.5)),
                   join_depth_change_max_m=float(abs(source_depth[k] - m.depth[k]).max()),
                   index_days=len(rows), index_start=stamp(times[0]), index_end=stamp(times[-1]),
                   index_unit=rows[0][2], index_max_gap_days=float(np.diff(times).max()/DAY),
                   index_uncovered_frames=int((~covered).sum()))
    return m, f, grid, obs, direct, covered, support


def integrated(va, vb, ha, hb):
    """Exact linearly varying speed × linearly varying wet depth, integrated over a unit edge."""
    q = (va * (2*ha + hb) + vb * (ha + 2*hb)) / 6
    for p, r, h, z in ((va, vb, ha, hb), (vb, va, hb, ha)):
        k = (h > 0) & (z < 0)
        w = h[k] / (h[k] - z[k])
        q[k] = w * h[k] * (3 * p[k] + w * (r[k] - p[k])) / 6
    q[(ha <= 0) & (hb <= 0)] = 0.
    return q


def boundary(m, f):
    """Return seaward transport on each edge, including stage and dry terms separately."""
    join = m.edges["delta"]
    sea = [e for name, edges in m.edges.items() if name != "delta" for e in edges]
    en = edge_normals(m, join)
    a, b = en[:, :2].astype(int).T
    nx, ny = -en[:, 2:].T  # into the mesh from upstream
    w = np.hypot(nx, ny)
    reverse = edge_normals(m, [edge[::-1] for edge in join])
    np.testing.assert_allclose(en[:, 2:], reverse[:, 2:])
    # Outward normals must point away from the incident triangle's centre.
    centres = np.c_[m.x[m.tri].mean(1), m.y[m.tri].mean(1)]
    for i, j, ux, uy in en:
        hit = (m.tri == i).any(1) & (m.tri == j).any(1)
        assert hit.sum() == 1
        assert np.dot(centres[hit][0] - [m.x[int(i)], m.y[int(i)]], [ux, uy]) < 0
    u, v, z = (f[k] for k in ("u", "v", "level"))
    va, vb = (u[:, k] * nx + v[:, k] * ny for k in (a, b))
    # Reproduce the operational dtype in endpoint sums.
    vel = (u[:, a] + u[:, b]) / 2 * nx + (v[:, a] + v[:, b]) / 2 * ny
    ha, hb = (m.depth[k] + z[:, k] for k in (a, b))
    d0 = (m.depth[a] + m.depth[b]) / 2
    depth = (ha + hb) / 2
    q = vel * depth.clip(min=0)
    np.testing.assert_allclose(q[0], -edge_flux(m, en, u[0], v[0], z[0]), atol=1e-8)
    unit = correct.unit_outflow(m, join, sea)
    unit0 = -edge_flux(m, en, *unit, np.zeros(len(m.x)))
    steady = ((unit[0][a] + unit[0][b]) / 2 * nx + (unit[1][a] + unit[1][b]) / 2 * ny)
    graph = coo_matrix((np.ones(len(a)), (a, b)), shape=(len(m.x),len(m.x)))
    labels = connected_components(graph, directed=False)[1][a]
    groups = {}
    for key in np.unique(labels):
        k = labels == key
        ix = np.unique(np.r_[a[k], b[k]])
        groups[str(min(ix))] = dict(lon=float(m.lon[ix].mean()), lat=float(m.lat[ix].mean()),
                                    edges=int(k.sum()), length_m=float(w[k].sum()),
                                    area_m2=float(w[k] @ d0[k]), transport=summaries(q[:, k].sum(1)),
                                    added_fraction=float(unit0[k].sum()))
    checks = dict(openings=groups, west_at_one_m_s_m3s=float(-nx @ d0),
                  unit_at_still_depth=float(unit0.sum()), shoaling_dry_edges=int((depth < 0).sum()),
                  exact_linear=summaries(integrated(va,vb,ha,hb).sum(1)),
                  still=summaries(vel @ d0),
                  varying_level=summaries((vel * (depth - d0)).sum(1)),
                  dry_adjustment=summaries((vel * (-depth).clip(min=0)).sum(1)))
    return q.sum(1), depth.clip(min=0) @ steady, unit, checks

def transects(m, f, grid, unit, net, scale, added, cfg):
    """Separate discharge implied on a downstream line from storage in the intervening mesh."""
    out = {}
    cuts = [("Benicia",(-122.125,38.030),(-122.125,38.071)),
            ("Carquinez",(-122.225,38.035),(-122.225,38.085)),
            ("Richmond",(-122.4,37.93),(-122.51,37.93)),
            ("Golden Gate",*cfg["mouth"]["line"])]
    for name, p, q in cuts:
        a,b = (np.asarray(m.lonlat_to_xy(*r)) for r in (p, q))
        # Traverse the cut so that water on the left lies seaward.
        n = np.array([a[1]-b[1], b[0]-a[0]]) / np.linalg.norm(b - a)
        pts = exchange.line_points(m,a,b)
        flux = exchange.line_flow(m, pts, f, n).sum(1)
        mode = dict(u=unit[0][None], v=unit[1][None], level=f["level"])
        gain = exchange.line_flow(m, pts, mode, n).sum(1)
        finer = exchange.line_points(m,a,b,12.5)
        diff = exchange.line_flow(m,finer,f,n).sum(1) - flux
        side = exchange.sides(m, a,b,m.lonlat_to_xy(-122.099,38.043))
        tri = m.tri[side]
        assert set(np.unique(m.edges["delta"])).issubset(set(tri.flatten()))
        assert not set(tri.flatten()).intersection(np.unique(m.edges["coast"]))
        i,j,k = tri.T
        area = abs((m.x[j]-m.x[i])*(m.y[k]-m.y[i]) - (m.x[k]-m.x[i])*(m.y[j]-m.y[i]))/2
        weights = np.bincount(tri.ravel(),np.repeat(area/3,3),minlength=len(m.x))
        volume = np.empty(len(grid))
        for s in range(0,len(grid),125):
            sl = slice(s,s+125)
            volume[sl] = np.maximum(f["level"][sl] + m.depth,0) @ weights
        storage = np.diff(volume) / np.diff(grid)
        def budget(err):
            return summaries((err[1:]+err[:-1])/2 - storage)
        out[name] = dict(width_m=len(pts[0])*pts[-1], storage_area_km2=area.sum()/1e6,
                         raw=summaries(flux), mean_resolution_shift_m3s=float(diff.mean()),
                         storage_rate=summaries(storage), raw_budget=budget(net-flux),
                         response_per_added_m3s=summaries(gain),
                         corrected=summaries(flux+added*gain),
                         corrected_budget=budget(net-flux+added*(scale-gain)))
    return out


def sites(m, unit, added):
    change = np.hypot(*unit) * np.mean(added) * 100
    xy = {"s06010":(-122.125252,38.034630), "s08010":(-122.42233,37.91625),
          "s09010":(-122.34434,37.80820), "s10010":(-122.34775,37.80097),
          "Port Chicago":(-122.0395,38.056), "Golden Gate":(-122.478,37.818)}
    out = {}
    for site, p in xy.items():
        x,y = m.lonlat_to_xy(*p)
        r = np.hypot(m.x-x,m.y-y)
        j = r.argmin()
        out[site] = dict(node=int(j), distance_m=float(r[j]), depth_m=m.depth[j],
                         at_mean_addition_cm_s=float(change[j]))
    box = (m.lon > -122.56)&(m.lon < -122.225)&(m.lat > 37.93)&(m.lat < 38.25)
    for name,mask in [("deep",m.depth>=8), ("shoal",m.depth<3)]:
        idx = box & mask
        out[name] = dict(nodes=int(idx.sum()), speed_change_cm_s=summaries(change[idx]))
    return out


def evaluate(root, issue):
    m, f, grid, obs, direct, covered, support = load_inputs(root,issue)
    net,scale,unit,checks = boundary(m,f)
    rate = 3600 / support["step_s"]
    def smooth(x):
        return correct.tidal_mean(x,rate)
    low = smooth(net)
    added = obs - low
    if np.min(scale) < 0.5 or np.max(scale) > 2.:
        raise ValueError("unit flow response out of bounds")
    weighted = added / scale
    masks = dict(all=np.ones(len(net),bool), observations=covered,
                 interior=covered & np.isfinite(correct.tidal_mean(net,rate,edges="missing")),
                 first=(np.arange(len(net))<len(net)//2) & covered,
                 second=(np.arange(len(net))>=len(net)//2) & covered)
    fields = dict(uncorrected=net, tidal_mean=low, outflow_index=obs, added=added,
                  correction_response=scale, corrected=net+scale*added,
                  corrected_lowpass=smooth(net+scale*added),
                  corrected_lowpass_err=smooth(net+scale*added)-obs,
                  normalized_lowpass_err=smooth(net+scale*weighted)-obs,
                  normalized_change=weighted-added)
    by_time = {label:dict(n=int(mask.sum()),**{key:summaries(x[mask]) for key,x in fields.items()})
               for label,mask in masks.items() if mask.any()}
    sampling = dict(held_mean=float(net[direct].mean()),
                    interlaced_means=[float(net[i::2].mean()) for i in (0,1)])
    return dict(support=support, section=checks, by_time=by_time, sampling=sampling,
                downstream=transects(m,f,grid,unit,net,scale,added,exchange.load(REGION)),
                currents=sites(m,unit,added))


if __name__ == "__main__":
    root, dest = map(Path,sys.argv[1:3])
    outcome = evaluate(root,sys.argv[3] if len(sys.argv)>3 else "20261230T2100Z")
    with dest.open("x") as fp:
        json.dump(outcome,fp,indent=2,allow_nan=False)
        fp.write("\n")
