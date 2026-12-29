"""A deep strip is the largest contiguous run below the low quartile within each wet cut."""

from mouth_widths import (
    ROOT,
    SCENES,
    XY,
    json,
    np,
    observe,
    rasterio,
    save,
    terrain,
)
from scipy.ndimage import label


def span(mask):
    idx, n = label(mask)
    return int(max(np.bincount(idx)[1:])) * 10 if n else 0


def deep():
    receipt = json.loads((ROOT / "scenes.json").read_text())
    tr = rasterio.Affine(*receipt["selected"][SCENES[0]]["transform"][:6])
    a, b = (observe(n, receipt) for n in SCENES)
    ok = a[0] & b[0]
    z = terrain(ok.shape, tr)
    results = {}
    model = json.loads((Path(__file__).parent / "widths.json").read_text())["sections"]
    bank, lake = model["281"], model["297"]
    assert bank["level_m"][2] == lake["level_m"][2] == 1.0
    for mask in ("positive", "strong", "water"):
        wet = ok & a[1][mask] & b[1][mask]
        rows = []
        for lat in [38.052, 38.049, 38.046, 38.043, 38.040]:
            x, y = (~tr) * XY.transform(-121.795, lat)
            i, j = int(y), int(x)
            line, n = label(wet[i])
            assert line[j] != 0
            s = z[i, line == line[j]]
            levels = np.nanpercentile(s, [10, 25, 50])
            rows.append(
                dict(
                    lat=lat,
                    level=levels.tolist(),
                    length=[span(s <= l) for l in levels],
                )
            )
        spans = [r["length"][1] for r in rows]
        result = results[mask] = dict(
            rows=rows, min_m=int(min(spans)), median_m=float(np.median(spans))
        )
        for k in ["min", "median"]:
            increase = result[k + "_m"] - bank["width_m"][2]
            result[k + "_share"] = float(
                np.clip(
                    increase
                    * bank["length_m"]
                    / (lake["width_m"][2] * lake["length_m"]),
                    0,
                    1,
                )
            )
        print(mask, spans, result["min_share"], result["median_share"])
    save("corridor.json", results)


if __name__ == "__main__":
    from pathlib import Path

    deep()
