"""Screen added through-paths with two optical masks and a wet-only geodesic."""

from habitat import ROOT, IN, SCENES, rasterio, XY, terrain, observe, json, np
from sherman import save
import zipfile
from shapely.geometry import LineString
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt


def routes():
    with zipfile.ZipFile(IN / "extract.zip") as file:
        x = json.loads(file.read("geometry.json"))
    line = {
        e["id"]: LineString(list(zip(*XY.transform(*zip(*xy)))))
        for e, xy in zip(x["elements"], x["lines"])
        if e["id"] in (281, 284, 297, 299)
    }
    yield "western", line[281].coords[0], line[297].coords[-1]
    yield (
        "middle",
        line[299].coords[0],
        line[284].interpolate(0.5, normalized=True).coords[0],
    )


def route(start, end, f, wet, elev):
    straight = LineString([start, end])
    px = np.floor(
        [
            (~f) * straight.interpolate(d).coords[0]
            for d in np.arange(0, straight.length, 5)
        ]
    ).astype(int)
    col, row = px.T
    near, which = distance_transform_edt(~wet, return_indices=True)
    a, b = which[:, row[[0, -1]], col[[0, -1]]].T
    result = dict(
        end_snap_m=near[tuple(px[[0, -1]].T[::-1])] * 10,
        axis=straight.length,
        open_fraction=wet[row, col].mean(),
    )
    coords = np.column_stack(np.where(wet))
    ids = np.full(wet.shape, -1, int)
    ids[wet] = np.arange(len(coords))
    ia, ib = ids[tuple(a)], ids[tuple(b)]
    # Four-neighbour graph cannot jump diagonally through a dry berm.
    i, j = [], []
    for axis in [0, 1]:
        x, y = np.moveaxis(ids, axis, 0)[:-1], np.moveaxis(ids, axis, 0)[1:]
        ok = (x >= 0) & (y >= 0)
        i.extend(x[ok])
        j.extend(y[ok])
    g = csr_matrix((np.full(len(i), 10.0), (i, j)), shape=(len(coords),) * 2)
    distance, before = dijkstra(g, indices=ia, directed=False, return_predecessors=True)
    if not np.isfinite(distance[ib]):
        return result
    back = [ib]
    while back[-1] != ia:
        back.append(before[back[-1]])
    zz = elev[tuple(coords[back].T)]
    result.update(wet_m=distance[ib], wet_elevation=np.nanpercentile(zz, [5, 50, 95]))
    return result


if __name__ == "__main__":
    r = json.loads((ROOT / "scenes.json").read_text())
    f = rasterio.Affine(*r["selected"][SCENES[0]]["transform"][:6])
    a, b = [observe(n, r) for n in SCENES]
    z = terrain(a[0].shape, f)

    def convert(x):
        if isinstance(x, np.ndarray):
            return x.tolist()
        return float(x)

    data = {
        key: {k: route(s, t, f, a[0] & b[0] & a[1][k] & b[1][k], z) for k in a[1]}
        for key, s, t in routes()
    }
    result = json.loads(json.dumps(data, default=convert, allow_nan=False))
    print(result)
    save("second-mouth.json", result)
