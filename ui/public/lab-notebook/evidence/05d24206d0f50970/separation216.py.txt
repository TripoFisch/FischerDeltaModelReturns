"""Conservative distance and return quality checks across both transport lines."""

from scipy.stats import binned_statistic
import numpy as np

from causeway216 import resolve
from viaduct216 import projected, locate, laser
from geometry216 import SHAPE
from sources216 import report, read, HERE, digest


def screen(classified, centre):
    idx, h, c = classified
    size = np.prod(SHAPE)
    served = c == 9
    total = lambda mask: np.bincount(idx[mask], minlength=size)
    count = total(served)
    ground = total((c == 2) | (c == 20))

    def aggregate(stat):
        return binned_statistic(
            idx[served], h[served], bins=np.arange(size + 1), statistic=stat
        ).statistic

    variation = aggregate("max") - aggregate("min")
    height = aggregate("median")
    base = (ground == 0) & (count >= 2)
    strict = base & (count >= 3) & (total(~served) == 0) & (variation <= 0.10)
    return {
        key: np.where(allowed.reshape(SHAPE) & centre, height.reshape(SHAPE), np.nan)
        for key, allowed in [("water", base), ("strict", strict)]
    }


def paired(z, y, top, bottom, width, shift):
    diffs = []
    for j in range(z.shape[1]):
        keep = np.isfinite(z[:, j])
        a = y - top[j] - shift
        b = bottom[j] + shift - y
        north = keep & (a >= 40) & (a <= width)
        south = keep & (b >= 40) & (b <= width)
        if north.any() and south.any():
            diffs.append(float(np.median(z[north, j]) - np.median(z[south, j])))
    return {
        "n": len(diffs),
        "p10_50_90": np.percentile(diffs, [10, 50, 90]).tolist() if diffs else [],
    }


def survey():
    _, lines = locate()
    _, highway = resolve()
    x, y = projected()
    main = lines["8-E Main St"]
    rail = lines["9-Sierra RR"]
    top, bottom = np.maximum(main, rail), np.minimum(main, rail)
    centre = ((y[:, None] >= top + 40) | (y[:, None] <= bottom - 40)) & (
        abs(y[:, None] - np.array([highway(xx) for xx in x])) >= 40
    )
    runs = {}
    good = True
    for label in read(HERE / "flight.json")["strips"]:
        cases = runs[label] = {}
        for mode, z in screen(laser(label), centre).items():
            case = cases[mode] = {}
            for width in (200, 300):
                controls = case[str(width)] = {
                    str(s): paired(z, y, top, bottom, width, s)
                    for s in (-250.0, 0.0, 250.0)
                }
                ok = all(r["n"] >= 20 for r in controls.values())
                good &= ok and controls["0.0"]["p10_50_90"][1] > max(
                    0.12,
                    controls["250.0"]["p10_50_90"][1],
                    controls["-250.0"]["p10_50_90"][1],
                )
    return dict(
        qualified=good,
        paired=runs,
        span_m_p05_50_95=np.nanpercentile(top - bottom, [5, 50, 95]).tolist(),
    )


def scale():
    from widths216 import records
    from geometry216 import ROOT

    visits, files = records()
    stages = read(HERE / "stage.json")
    when = read(HERE / "flight.json")["time_range"][0][:10]
    same_day = [r["item"] for r in stages["rows"] if r["when"][:10] == when]
    result = dict(components={}, survey_sha=files["sections"], coincident=same_day)
    for row in read(ROOT / "floodonset" / "sections.json")["features"]:
        f = row["properties"]
        key = f["time"]
        if key not in visits:
            continue
        area = float(f["channel_area"]) * 0.3048**2
        flow = float(f["channel_flow"]) * 0.3048**3
        assert f["channel_area_unit"] == "ft^2" and f["channel_flow_unit"] == "ft^3/s"
        speed = flow / area
        a = visits[key]
        idx = a["names"].index(f["channel_name"])
        result["components"].setdefault(key, []).append(
            dict(
                visit=a["id"],
                label=f["channel_name"],
                quality=a["rated"],
                downstream_m=a["offset_m"][idx],
                area_m2=area,
                flux_m3s=flow,
                velocity_mps=speed,
                velocity_head_m=speed * speed / 19.62,
            )
        )
    assert len(result["components"]) == 14
    return result


if __name__ == "__main__":
    assert __debug__
    receipt = survey()
    receipt["source"] = digest(HERE / "rail.json")
    receipt["scale"] = scale()
    print(
        receipt["qualified"],
        receipt["span_m_p05_50_95"],
        receipt["scale"]["coincident"],
    )
    for k, p in receipt["paired"].items():
        for branch, b in p.items():
            print(k, branch, {key: g["0.0"] for key, g in b.items()})
    print(
        [
            (
                key[:10],
                r["label"],
                r["downstream_m"],
                round(r["velocity_mps"], 3),
                round(r["velocity_head_m"], 3),
            )
            for key, records in receipt["scale"]["components"].items()
            for r in records
        ]
    )
    report(receipt, "corridor")
