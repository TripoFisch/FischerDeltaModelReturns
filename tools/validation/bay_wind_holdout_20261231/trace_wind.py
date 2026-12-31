"""Run and account for paired unit parcels on the unchanged two-dimensional transport."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np

from build import ARMS, LABELS, TIMES, Cycle
from compiler import compile_solver
from observe import require, digest, save

LAUNCHES = (0, 36, 46, 120, 240)
# Fixed geographic requests, longitude and latitude. Record the actual cell for each.
LOCATIONS = {
    "bay": {
        "san_pablo": (-122.36, 38.055),
        "grizzly": (-122.02, 38.12),
        "south_bay": (-122.15, 37.56),
        "gate": (-122.48, 37.82),
        "strait": (-122.20, 38.065),
        "shoal": (-122.42, 37.92),
    },
    "coast": {
        "shelf_north": (-123.317, 38.235),
        "shelf_south": (-122.838, 37.750),
    },
}


def starting_cells(reach, name, partner):
    """Each cell adjoining the join appears once, even if it owns two edges."""
    geom = reach.geometry
    mesh = reach.mesh
    edges = {tuple(sorted(e)) for e in geom["edges"][partner]}
    selection = {}
    for i, (a, b, c) in enumerate(mesh.triangles):
        for edge in ((a, b), (b, c), (c, a)):
            pair = tuple(sorted(edge))
            if pair in edges:
                require(pair not in selection, "not a boundary edge")
                selection[pair] = i
    require(len(edges) == len(selection) == 66, "incomplete join")
    coords = np.column_stack((geom["lon"], geom["lat"]))[mesh.triangles].mean(axis=1)

    def seed(i, key):
        return dict(cell=i, site=key, xy=mesh.xy[mesh.triangles[i]].mean(axis=0).tolist(),
                    lon_lat=coords[i].tolist(), depth_m=float(mesh.depth_m[mesh.triangles[i]].mean()))
    points = [seed(i, "join") for i in sorted(set(selection.values()))]
    for key, (lon, lat) in LOCATIONS[name].items():
        diff = np.radians(coords-(lon, lat)) * (np.cos(np.radians(lat)), 1)
        distance = 6371000.*np.linalg.norm(diff, axis=1)
        i = int(distance.argmin())
        require(distance[i] < 5000., "release too far from requested coordinate")
        point = next((s for s in points if s["cell"] == i), None)
        if point is None:
            point = seed(i, key)
            points.append(point)
        point.setdefault("requests", []).append(
            dict(label=key, lon_lat=[lon, lat], offset_m=float(distance[i])))
    require(len({p["cell"] for p in points}) == len(points), "duplicate release")
    return points


def carrier(reach):
    files, times = [], []
    for (kind, _), day in sorted(reach.days.items()):
        t = day.layout.times
        if kind == "flow" and t[-1] >= TIMES[0] and t[0] <= TIMES[-1]:
            files.append(day.path)
            times.extend(v for v in t if TIMES[0] <= v <= TIMES[-1])
    np.testing.assert_array_equal(times, TIMES)
    return files


def releases(c):
    result = []
    seeds = [starting_cells(c.reaches[k], k, LABELS[1-i]) for i, k in enumerate(LABELS)]
    for hour in LAUNCHES:
        for i, group in enumerate(seeds):
            for p in group:
                result.append(dict(**p, start=hour, mesh=i, tag=len(result)+1))
    return result


def prepare(c, cells, folder, arm):
    def line(row):
        return " ".join(map(str, row))
    rows = [str(TIMES[0]), "0" if arm=="water" else ".01"]
    branch = "control" if arm == "water" else arm
    for i, k in enumerate(LABELS):
        reach = c.reaches[k]
        m = reach.mesh
        edges = reach.geometry["edges"]
        rows.extend((str(len(m.xy)), line(m.xy[:, 0]), line(m.xy[:, 1]), line(m.depth_m)))
        for group in (m.triangles, edges["open"]+edges.get("delta", []), edges[LABELS[1-i]]):
            rows.append(str(len(group)))
            rows.extend(map(line, group))
        wind = [path for name in ("supplied", branch) for path in sorted((folder/k/name).glob("*.fdf"))]
        for group in (carrier(reach), wind):
            require(group and all(len(str(p).split())==1 for p in group), "unsupported field path")
            rows.append(str(len(group)))
            rows.extend(map(str, group))
    for h in range(len(TIMES)):
        additions = [s for s in cells if s["start"] == h]
        rows.append(str(len(additions)))
        rows.extend(line([s["mesh"], s["tag"], *s["xy"]]) for s in additions)
    return "\n".join(rows).encode()


def run(solver, payload, cells):
    with tempfile.TemporaryFile() as tmp:
        subprocess.run([str(solver)], input=payload, stdout=tmp, check=True)
        tmp.seek(0)
        data = np.loadtxt(tmp, delimiter=",")
    ledger = data[data[:,1] == -1]
    np.testing.assert_array_equal(ledger[:,0], np.arange(len(TIMES)))
    start = np.asarray([p["start"] for p in cells])
    born = np.arange(len(TIMES))[:, None] >= start
    np.testing.assert_array_equal(ledger[:,3], born.sum(axis=1)-np.bincount(start, minlength=len(TIMES)))
    xy = np.full((*born.shape,2), np.nan)
    location = np.full(born.shape,-1,dtype=np.int8)
    live = data[data[:,1] >= 0]
    t, where, tags = live[:,:3].astype(int).T
    x = tags-1
    require(0 <= x.min() <= x.max() < len(cells), "wrong tag")
    require(np.isfinite(live).all(), "invalid position")
    xy[t,x] = live[:,3:]
    location[t,x] = where
    valid = location >= 0
    require(len(live)==valid.sum(), "duplicate tag")
    np.testing.assert_allclose(xy[start,np.arange(len(cells))], [p["xy"] for p in cells])
    np.testing.assert_array_equal((born & ~valid).sum(axis=1), ledger[:,4])
    require(not np.any(valid[1:] & ~valid[:-1] & born[:-1]), "lost route returned")
    return xy, location


def fate(location):
    # Hourly snapshots can miss a crossing immediately followed by a return.
    a, b = location[1:], location[:-1]
    changes = (a >= 0) & (b >= 0) & (a != b)
    return dict(total=location.shape[1], exits=int((location[-1]<0).sum()),
                changes=int(changes.sum()), crossed=int(changes.any(axis=0).sum()),
                bay=int((location[-1]==0).sum()), coast=int((location[-1]==1).sum()))


def contrast(a, b, start):
    def summary(t, mask):
        x = a[0][t]
        y = b[0][t]
        at = (a[1][t] >= 0) & mask
        bt = (b[1][t] >= 0) & mask
        pair = at & bt
        d = np.linalg.norm(x[pair]-y[pair], axis=1)
        return dict(started=int(mask.sum()), paired=len(d), only_a=int((at&~bt).sum()),
                    only_b=int((bt&~at).sum()), both_out=int((mask&~(at|bt)).sum()),
                    median_m=float(np.median(d)) if len(d) else None,
                    p90_m=float(np.percentile(d, 90)) if len(d) else None)
    return dict(by_hour={t: summary(t, start<=t) for t in (39, 40, 45, 46, 72, 168, 336)},
                final_by_start={s: summary(-1, start==s) for s in LAUNCHES})


def simulate(cycle, folder, build_dir, destination):
    c = Cycle(cycle/"versions/ours")
    seeds = releases(c)
    start = np.array([s["start"] for s in seeds])
    solver = compile_solver(build_dir)
    results = {}
    for name in ("water", *ARMS):
        results[name] = run(solver, prepare(c,seeds,folder,name), seeds)
        print(name, fate(results[name][1]), flush=True)
    # All three windage branches are identical before the Bay runs out of wind.
    for name in ARMS[1:]:
        for a, b in zip(results["control"], results[name], strict=True):
            np.testing.assert_array_equal(a[:40], b[:40])
    destination.mkdir(mode=0o700, exist_ok=False)
    save(destination/"seeds.json", seeds)
    records = {k+"_"+field: v for k, pair in results.items()
               for field, v in zip(("xy", "where"), pair, strict=True)}
    np.savez_compressed(destination/"tracks.npz", clock=TIMES, **records)
    summary = dict(
        locations={k: fate(x[1]) for k, x in results.items()},
        matched={a+"_vs_"+b: contrast(results[a],results[b],start)
                 for a,b in [("control","water"), ("direct","water"), ("connected","water"),
                             ("direct","control"), ("connected","control"), ("connected","direct")]},
        binary=digest(solver.read_bytes()), flow={k:{f.name:digest(f.read_bytes())
              for f in carrier(c.reaches[k])} for k in LABELS})
    save(destination/"drift.json", summary)
    print(json.dumps(summary["matched"]["connected_vs_control"]["by_hour"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "folder", "build", "out"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    simulate(args.cycle, args.folder, args.build, args.out)
