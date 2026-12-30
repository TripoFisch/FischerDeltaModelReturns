"""Finish the profile where the NOAA survey crosses its tile edge."""

from compare import NORTH, WEST, ROOT, HERE, load
from compare import report, Affine, map_coordinates, sha, summarize, tr
from west import neighbours
import json
import numpy as np


def main():
    receipt = json.loads((HERE / "survey.json").read_bytes())
    src = receipt["profile"]
    a = np.asarray(tr.transform(*src["start"]))
    b = np.asarray(tr.transform(*src["nearest"]))
    r = np.linspace(0, 1, src["count"])
    x, y = a[:, None] + (b - a)[:, None] * r
    values = []
    urls = []
    for key in ("profile0", "north0", "west"):
        with np.load(ROOT / (key + ".npz")) as p:
            raw = p["z"]
            loc = Affine(*p["transform"])
            j, i = ~loc * (x, y)
            assert int(p["crs"]) == 3717 and loc.a == 0.5 and loc.e == -0.5
            v = map_coordinates(raw, (i - 0.5, j - 0.5), order=0, cval=np.nan)
            values.append(v.astype(float))
            urls.append(str(p["url"]))
    assert urls[-1] == next(neighbours())
    assert urls[0] == urls[1] == src["surveys"]["0"]["url"]
    data = np.where(np.isfinite(values[0]), values[0], values[1])
    unsupported = int((~np.isfinite(data)).sum())
    combined = np.where(np.isfinite(data), data, values[2]) * 1200 / 3937
    assert np.isfinite(combined).all()
    fine, _ = load()
    q = fine[np.floor(NORTH - y).astype(int), np.floor(x - WEST).astype(int)] * 0.01
    result = dict(
        sources=sorted(set(urls)),
        distance_to_crest_m=float(r[np.argmax(combined)] * src["length_m"]),
        crest_m=float(combined.max()),
        failure_m=float(combined[0]),
        centre_m=float(combined[-1]),
        western_count=unsupported,
        minus_one_metre=summarize(combined - q),
        input_sha256=sha(HERE / "survey.json"),
    )
    print(result)
    report(result, HERE / "western.json")


if __name__ == "__main__":
    main()
