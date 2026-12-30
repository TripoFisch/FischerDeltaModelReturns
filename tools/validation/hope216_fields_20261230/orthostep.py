"""Direct tests of narrow strips and abrupt breaks on public pre-flood orthophotos."""

import numpy as np
from pyproj import Transformer
from field_sources import HERE, sha, emit
from orthoindex import request
from orthostrips import extract
from fixedline import line
from pixels import POSE

SAMPLE = 0.5


def profiles(edge, data, valid, pose):
    if edge.vertical:
        raise ValueError("Orthophotos cover the registered horizontal strip only")
    x, y = POSE * edge.points(trim=0.05, n=edge.length * 10)
    offsets = np.arange(-540 + 0.25, 540, 0.5)
    x, y = np.broadcast_arrays(
        x[None, :], y[None, :] - offsets[:, None] * edge.wet_sign
    )
    tr = Transformer.from_crs(32610, 26910, always_xy=True)
    cols, rows = ~pose * tr.transform(x, y)
    i, j = np.floor(rows).astype(int), np.floor(cols).astype(int)
    assert (
        i.min() >= 0
        and j.min() >= 0
        and i.max() < data.shape[1]
        and j.max() < data.shape[2]
    )
    rgbir = data[:, i, j].astype(np.float64)
    red, _, _, nir = rgbir
    ok = valid[i, j] & (nir + red > 0)
    rgbir[:, ~ok] = np.nan
    v = (nir - red) / np.where(ok, nir + red, np.nan)
    return offsets, dict(bright=np.mean(rgbir[:3], axis=0), vegetation=v)


def difference(offsets, image, x, width):
    a = int(round((x - offsets[0] + 0.25) / SAMPLE))
    n = int(width / SAMPLE)

    def section(start):
        group = image[start : start + n]
        assert len(group) == n
        return np.mean(group, axis=0)

    edge = section(a) - section(a - n)
    offset = a - n // 2
    ridge = section(offset) - (section(offset - n) + section(offset + n)) * 0.5
    return {"step": edge, "strip": ridge}


def describe(delta):
    v = delta[np.isfinite(delta)]
    return dict(
        n=len(v),
        signed=float(np.median(v)) if len(v) else None,
        direction=float(max(np.sum(v > 0), np.sum(v < 0)) / len(v)) if len(v) else None,
    )


def control(offsets, photo, width):
    offsets0 = [0, -5, 5] + [v for v in range(-500, 501, 10) if abs(v) >= 40]
    all_cases = {
        x: {
            key: describe(values)
            for key, values in difference(offsets, photo, x, width).items()
        }
        for x in offsets0
    }
    result = {}
    for key in ("step", "strip"):
        anchor = all_cases[0][key]
        eligible = lambda r: r["n"] >= 0.8 * photo.shape[1]
        candidates = [
            r[key] for dx, r in all_cases.items() if abs(dx) >= 40 and eligible(r[key])
        ]
        values = np.array([abs(s["signed"]) for s in candidates])
        rank = (
            float(np.mean(values < abs(anchor["signed"])))
            if eligible(anchor) and len(values)
            else None
        )
        result[key] = dict(
            line=anchor,
            rank=rank,
            count=len(candidates),
            shifted=[all_cases[x][key] for x in (-5, 5)],
            quantiles=np.quantile(values, [0.1, 0.5, 0.9]).tolist()
            if len(values)
            else [],
            supports=bool(
                rank is not None
                and rank >= 0.9
                and anchor["direction"] >= 0.8
                and len(values) == 94
            ),
        )
    return result


def checks():
    d = np.arange(-540 + 0.25, 540, 0.5)
    for width in (3, 10, 20):
        step = (d > 0)[:, None] * np.ones((1, 50))
        lane = (abs(d) < width * 0.5)[:, None] * np.ones((1, 50))
        a = difference(d, step, 0, width)
        b = difference(d, lane, 0, width)
        assert np.all(a["step"] == 1.0) and np.all(a["strip"] == 0.0)
        assert np.all(b["step"] == 0.0) and np.all(b["strip"] == 1.0)
        assert np.all(difference(d, 1 - step, 0, width)["step"] == -1.0)
        step[:, :20] = np.nan
        assert not control(d, step, width)["step"]["supports"]
    return dict(reversal=True, step=True, ridge=True, partial=True)


def run():
    cases, source = request()
    records = {}
    edge = line()
    check = checks()
    for item in cases:
        data, valid, pose, proof = extract(item)
        offsets, tests = profiles(edge, data, valid, pose)
        out = {}
        for name, v in tests.items():
            out[name] = {str(k): control(offsets, v, k) for k in (3, 10, 20)}
        year = proof["date"][:4]
        if year in records:
            raise ValueError("Revised acquisitions require a new study")
        records[year] = dict(source=proof, contrasts=out)
    agreements = {}
    for key in ("step", "strip"):
        for k in ("3", "10", "20"):
            grouped = []
            for year, value in records.items():
                ok = [v[k][key]["supports"] for v in value["contrasts"].values()]
                if all(ok):
                    grouped.append(year)
            agreements[key + k] = grouped
    return dict(
        checks=check,
        source=source,
        frame=sha(HERE / "frame.json"),
        scenes=records,
        joint=agreements,
        supported=any(len(r) >= 2 for r in agreements.values()),
    )


if __name__ == "__main__":
    evidence = run()
    for y, row in evidence["scenes"].items():
        print(y)
        for name, c in row["contrasts"].items():
            print(
                name,
                [
                    (
                        w,
                        key,
                        round(s["line"]["signed"], 3),
                        round(s["line"]["direction"], 3),
                        round(s["rank"], 3),
                    )
                    for w, x in c.items()
                    for key, s in x.items()
                ],
            )
    print(evidence["joint"])
    emit(evidence, "aerial")
