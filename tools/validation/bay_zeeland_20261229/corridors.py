"""Survey-only area partitions and maps for the three predeclared water paths."""

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import dijkstra

from harness import ROOT, TARGETS, save
from terrain import STEP, X0, Y0, bed, component_wet, positions

A = json.loads(Path("anchors.json").read_bytes())
CELLSIZE = STEP**2
HISTORY = hashlib.sha256(
    b"".join(
        Path(name).read_bytes()
        for name in ("anchors.json", "corridors.py", "terrain.sha256", "survey.sha256")
    )
).hexdigest()


def layout(key):
    return {
        x: np.array(
            [A["nodes"][k] if isinstance(k, str) else k for k in A["reaches"][x]], float
        )
        for x in A["layouts"][key]
    }


def endpoints(name):
    parts = A["reaches"][name]
    return parts[0], parts[-1]


def distance(xy):
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]


def along(xy, d):
    return np.column_stack([np.interp(d, distance(xy), v) for v in xy.T])


def interface(index, wet):
    first = []
    second = []
    for k in (False, True):
        z = wet.T if k else wet
        i = index.T if k else index
        mask = z[:, 1:] & z[:, :-1]
        first.append(i[:, :-1][mask])
        second.append(i[:, 1:][mask])
    return np.concatenate(first), np.concatenate(second)


def adjacency(z):
    # The distance search uses all surveyed pathways below +3 m. Do not count
    # disconnected negative-depth pockets in the hydraulic cross sections.
    wet = component_wet(z, 3.0)
    recorded = component_wet(z, 0.0)
    assert (wet[recorded]).all()
    keep = wet & (recorded | (z >= 0))
    index = np.full(wet.shape, -1, dtype=np.int32)
    index[wet] = np.arange(wet.sum())
    a, b = interface(index, wet)
    elevated = z[wet].clip(min=0.0)
    duration = STEP * (1.0 + 10.0 * np.maximum(elevated[a], elevated[b]))
    graph = sparse.csr_matrix((duration, (a, b)), shape=(wet.sum(), wet.sum()))
    graph = graph + graph.T
    idx = np.full(wet.shape, -1, dtype=np.int32)
    idx[keep] = np.arange(keep.sum())
    x, y = interface(idx, keep)
    return wet, keep, index, graph, x, y


def assign(z, wet, keep, index, graph, layout_name):
    curves = layout(layout_name)
    i = np.full(int(wet.sum()), -1, dtype=np.int16)
    dist = np.zeros_like(i, dtype=float)
    audit = {}
    for key in sorted(curves):
        n = list(curves).index(key)
        xy = curves[key]
        chain = distance(xy)
        s = np.linspace(0, chain[-1], 1 + int(np.ceil(chain[-1] / 10)))
        x, y = np.floor((along(xy, s) - [X0, Y0]) / STEP).astype(int).T
        depth = -z[y, x]
        ids = index[y, x]
        assert depth.min() > 0 and np.all(ids >= 0), (key, np.nanmin(depth))
        mask = i[ids] == -1
        i[ids[mask]] = n
        dist[ids[mask]] = s[mask]
        audit[key] = {
            "min_depth_m": depth.min(),
            "length_m": chain[-1],
            "endpoints": list(endpoints(key)),
            "sample_n": len(depth),
        }
    seeds = np.flatnonzero(i >= 0)
    d, _, source = dijkstra(
        graph, directed=True, indices=seeds, min_only=True, return_predecessors=True
    )
    assert source.min() >= 0 and np.isfinite(d).all()
    chosen = source[keep[wet]]
    route = i[chosen]
    along_m = dist[chosen]
    levels = z[keep]
    for j, name in enumerate(curves):
        use = route == j
        nominal = use & (levels < 0.0)
        audit[name].update(
            floodable_area_m2=CELLSIZE * int(use.sum()),
            nominal_area_m2=CELLSIZE * int(nominal.sum()),
            volume_m3=-levels[nominal].sum() * CELLSIZE,
        )
    return audit, route, along_m


def pathname(key):
    return ROOT / f"cells-{key}.npz"


def read(key):
    with np.load(pathname(key)) as d:
        assert str(d["tag"]) == HISTORY and str(d["key"]) == key
        return {k: d[k] for k in ("level", "route", "along", "i", "j")}


def preview(name, routes, keep, levels, ax):
    curves = layout(name)
    from matplotlib import pyplot as plt
    from matplotlib.colors import ListedColormap

    tags = np.full(keep.shape, -1, dtype=np.int16)
    tags[keep] = np.where(levels < 0.0, routes, len(curves))
    tags = np.ma.masked_less(tags, 0)
    palette = ListedColormap(
        [plt.get_cmap("tab20")(k) for k in range(len(curves))] + ["#e7cba6"]
    )
    ax.set_facecolor("#eeede9")
    ax.imshow(
        tags,
        extent=[X0, X0 + keep.shape[1] * STEP, Y0, Y0 + keep.shape[0] * STEP],
        alpha=0.70,
        origin="lower",
        interpolation="nearest",
        cmap=palette,
        vmin=-0.5,
        vmax=len(curves) + 0.5,
    )
    for pts in curves.values():
        ax.plot(*pts.T, lw=1.2, color="#123552")
        ax.scatter(*pts[[0, -1]].T, s=11, color="#123552", zorder=4)
    for s in TARGETS:
        ax.scatter(
            *positions()[s],
            s=44,
            marker="o",
            facecolor="white",
            edgecolor="#833334",
            zorder=5,
        )
    ax.set(xlim=(34500, 76700), ylim=(382000, 412900))
    ax.tick_params(labelsize=8)
    ax.set_title(name.title(), loc="left", fontweight="bold")


def main():
    import matplotlib.pyplot as plt

    z, _ = bed()
    wet, keep, index, graph, x, y = adjacency(z)
    levels = z[keep]
    result = {}
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.9), sharey=True, sharex=True)
    for axis, name in zip(axs, A["layouts"], strict=True):
        audit, route, along_m = assign(z, wet, keep, index, graph, name)
        assert len(levels) == len(route) == len(along_m)
        keys = ["nominal_area_m2", "floodable_area_m2", "volume_m3"]
        result[name] = {
            "channels": audit,
            "sum": {k: sum(row[k] for row in audit.values()) for k in keys},
            "unconnected_pocket_m2": int((wet & (~keep)).sum()) * CELLSIZE,
            "sha256": hashlib.sha256(route.tobytes() + along_m.tobytes()).hexdigest(),
        }
        print(name, result[name]["sum"], flush=True)
        np.savez_compressed(
            pathname(name),
            tag=HISTORY,
            key=name,
            level=levels,
            route=route,
            along=along_m,
            i=x,
            j=y,
        )
        preview(name, route, keep, levels, axis)
    fig.suptitle(
        "Three hydraulic routes on the 2019 Eastern Scheldt bed",
        fontsize=15,
        fontweight="bold",
    )
    fig.text(
        0.05,
        0.068,
        "Colour separates channel assignments. Sand marks higher flats. Red rings mark interior gauges. RD New coordinates in metres.",
        fontsize=10,
    )
    fig.text(
        0.05,
        0.023,
        "Source: Rijkswaterstaat Vaklodingen, 2019 osch19biTT20, accessed through Deltares. Research routes only.",
        fontsize=9,
    )
    fig.tight_layout(rect=(0.015, 0.11, 1.0, 0.97))
    fig.savefig("routes.png", dpi=145)
    plt.close(fig)
    save("partitions", result)


if __name__ == "__main__":
    main()
