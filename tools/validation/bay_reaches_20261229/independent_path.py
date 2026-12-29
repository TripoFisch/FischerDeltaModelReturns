"""Reject short circuits along pre-existing connectors. One conservative mask at a time."""

from second_mouth import (
    IN,
    LineString,
    ROOT,
    SCENES,
    XY,
    json,
    observe,
    rasterio,
    route,
    routes,
    save,
    terrain,
    zipfile,
)
from rasterio.features import rasterize
from shapely.geometry import Point
from shapely.ops import unary_union

r = json.loads((ROOT / "scenes.json").read_text())
f = rasterio.Affine(*r["selected"][SCENES[0]]["transform"][:6])
a, b = [observe(n, r) for n in SCENES]
z = terrain(a[0].shape, f)
result = {}
with zipfile.ZipFile(IN / "extract.zip") as file:
    x = json.loads(file.read("geometry.json"))
lines = {
    e["id"]: LineString(list(zip(*XY.transform(*zip(*xy)))))
    for e, xy in zip(x["elements"], x["lines"])
    if e["id"] in (281, 283, 284, 297, 299, 300)
}
for k, s, t in routes():
    keys = (281, 297) if k == "western" else (283, 284, 299, 300)
    test = result[k] = {}
    for buffer in (30, 100, 200):
        old = unary_union([lines[n] for n in keys]).buffer(buffer)
        old = old.difference(Point(s).buffer(300)).difference(Point(t).buffer(300))
        clear = rasterize([(old, 1)], out_shape=z.shape, transform=f) == 0
        options = test[buffer] = {}
        for mask in ("positive", "water"):
            info = route(s, t, f, a[0] & b[0] & a[1][mask] & b[1][mask] & clear, z)
            print(k, buffer, mask, info.get("wet_m"), info["end_snap_m"])
            options[mask] = {
                n: v.tolist() if hasattr(v, "tolist") else v for n, v in info.items()
            }
save("independent-path.json", result)
