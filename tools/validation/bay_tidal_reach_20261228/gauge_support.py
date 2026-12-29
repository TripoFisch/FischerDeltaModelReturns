"""Inspect cross sections independently of the measured error."""

import hashlib
import json
import sys
import tomllib

import numpy as np
from shapely.geometry import Point

from branch import correct
from flow_truth import ROOT, TRANSFORM, channels
from replay_tide import CASES, HERE, PRIOR, qd, save, start, validate
from tidal_scores import get, measure

FOCUS = (106, 144, 310, 430, 495, 117, 229, 90)


def survey():
    import rasterio
    from PIL import Image, ImageDraw, ImageFont

    ids = json.loads((HERE / "aug19-flags.json").read_text())
    meters = json.loads((HERE / "public-flow.json").read_text())
    stations = tomllib.loads(
        (HERE.parents[2] / "regions/sf-bay-delta/overlays.toml").read_text()
    )["stations"]
    pos = {w["site"]: (w["lon"], w["lat"]) for w in stations}
    # DWR compliance-station table, point at the San Joaquin end.
    pos["TSL"] = (-121.686111, 38.103221)
    net = channels()
    im = Image.new("RGB", (1400, 1000), "#f5f8f8")
    d = ImageDraw.Draw(im)
    title = ImageFont.load_default(size=25)
    small = ImageFont.load_default(size=19)
    d.text((30, 18), "Where the Delta meters sit", font=title, fill="#123b49")
    d.text(
        (30, 61),
        "Looking along each positive channel axis. Orange marks the station and turquoise marks the axis.",
        fill="#315966",
        font=small,
    )
    path = ROOT / "dem.zip"
    with path.open("rb") as f:
        assert (
            hashlib.file_digest(f, "sha256").hexdigest()
            == "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
        )
    rows = {}
    with rasterio.open("zip://" + str(path) + "!dem_delta_10m_20250312.tif") as dem:
        assert dem.crs.to_epsg() == 26910
        for n, c in enumerate(FOCUS):
            s, r = next((s, r) for s, r in ids.items() if r["channel"] == c)
            xy = pos[r["site"]]
            p = np.array(TRANSFORM(*xy))
            geom, line = net[c]
            a = line.project(Point(p))
            center = np.array(line.interpolate(a).coords[0])
            v = np.array(line.interpolate(a + 20).coords[0]) - np.array(
                line.interpolate(max(0, a - 20)).coords[0]
            )
            left = np.array([-v[1], v[0]]) / np.linalg.norm(v)
            offset = float((p - center) @ left)
            width = 10 * int(np.ceil(max(350, abs(offset) + 100) / 10))
            across = np.arange(-width, width + 1, 10)

            z = np.array(
                [x[0] for x in dem.sample([p, *list(center + np.outer(across, left))])],
                float,
            )
            assert np.isfinite(z[0]) and abs(z[0]) < 200
            z[abs(z) > 200] = np.nan
            current = r["x"]
            if c == 495:
                current = geom["end_m"] * a / line.length
            meter = meters.get(str(c))
            diff = (
                np.linalg.norm(p - np.array(TRANSFORM(*meter["gauge"])))
                if meter
                else None
            )
            k = int(np.round(width / 10))
            lo = hi = k
            while lo > 0 and z[lo] < 1:
                lo -= 1
            while hi < len(across) - 1 and z[hi + 2] < 1:
                hi += 1
            rows[c] = {
                "site": r["site"],
                "name": s,
                "gauge": xy,
                "projected": a / line.length,
                "offset": offset,
                "separation": diff,
                "bed": z[0],
                "trough": np.nanmin(z[1 + lo : 2 + hi]),
                "missing": int(np.isnan(z).sum()),
                "coordinate": current,
                "change": geom["end_m"] * a / line.length - current,
            }
            x = 355 + 690 * (n % 2)
            y = 120 + 209 * (n // 2)
            d.rounded_rectangle(
                [x - 330, y - 5, x + 330, y + 192],
                radius=10,
                fill="white",
                outline="#ccdcdc",
            )
            d.text(
                (x - 310, y + 7), s + "   /   " + r["site"], font=small, fill="#123b49"
            )
            d.text(
                (x - 310, y + 35),
                f"{abs(offset):.0f} m {'left' if offset >= 0 else 'right'} of axis   |   bed {z[0]:.1f} m   |   section minimum {rows[c]['trough']:.1f} m",
                font=small,
                fill="#315966",
            )

            def xy_at(lateral, h, x=x, y=y, width=width):
                return x - 305 * lateral / width, y + 87 - 94 * np.clip(
                    h, -20, 5
                ) / 20.0

            path = [
                xy_at(dist, h)
                for dist, h in zip(across, z[1:], strict=True)
                if np.isfinite(h)
            ]
            d.polygon(
                [*path, (path[-1][0], y + 183), (path[0][0], y + 183)], fill="#bcc8bc"
            )
            d.line([xy_at(-width, 0), xy_at(width, 0)], fill="#298eff", width=2)
            d.line(path, fill="#416b64", width=2)
            for dist, h, color in [(0, z[k + 1], "#008b89"), (offset, z[0], "#eb6611")]:
                u, v = xy_at(dist, h)
                d.line([(u, y + 63), (u, v)], fill=color, width=3)
                d.ellipse([u - 5, v - 5, u + 5, v + 5], fill=color)
            print(
                c,
                round(offset),
                round(rows[c]["change"]),
                round(z[0], 1),
                None if diff is None else round(diff),
            )
    d.text(
        (28, 964),
        "DWR 10 m elevations. Blue is 0 m NAVD88. Orange marks show the bed beneath station coordinates. Intake depths are unknown.",
        font=small,
        fill="#315966",
    )
    im.save(HERE / "section-support.png")
    save("support.json", rows)


def replay(case, arm):
    sites = json.loads((HERE / "support.json").read_text())
    state, proof, all_obs, info = start(case)
    w, src, g, i, end, tr, clock, *_ = state
    if arm == "corridor":
        correct(state, info, arm)
    subset = []
    for c in FOCUS:
        name = sites[str(c)]["site" if c in (90, 229) else "name"]
        _, k, x = next(p for p in all_obs if p[0] == name)
        assert g.channel_ids[k] == c
        length = g.net.length[k]
        target = sites[str(c)]["projected"] * length
        span = length / g.net.n[k]
        for pos in [x, target, max(0, target - span), min(length, target + span)]:
            subset.append((name, k, pos))
    low = float("inf")

    def audit(j, q, *_):
        nonlocal low
        low = min(low, *[float(v.min()) for v in (q.c, q.cp, q.cn)])

    rr, y, _, b = qd.run(w, src, g, i, end, subset, every=3, start=tr, tally=audit)
    log = validate(case, state, proof, rr, y, b, low)
    data = y.reshape(len(rr), len(FOCUS), 4)
    with get(case, arm) as p:
        for n, c in enumerate(FOCUS):
            j = [s[0] for s in all_obs].index(
                sites[str(c)]["site" if c in (90, 229) else "name"]
            )
            np.testing.assert_array_equal(data[:, n, 0], p["y"][:, j])
    np.savez_compressed(
        HERE / (case + "-" + arm + "-points.npz"),
        t=clock[rr],
        keys=FOCUS,
        data=data,
        residual=log["residual"],
    )
    print(case, arm, log["residual"])


def compare():
    sites = json.loads((HERE / "support.json").read_text())
    results = {}
    for case in CASES:
        results[case] = {}
        with np.load(PRIOR / (case + "-observed.npz")) as p:
            for i, c in enumerate(FOCUS):
                name = sites[str(c)]["site" if c in (90, 229) else "name"]
                y = p["actual"][:, p["names"].tolist().index(name)]
                keep = np.isfinite(y)
                if keep.sum() < 24:
                    continue
                r = results[case][c] = {}
                for a in ("prior", "corridor"):
                    with np.load(HERE / (case + "-" + a + "-points.npz")) as z:
                        np.testing.assert_array_equal(p["t"], z["t"])
                        vals = z["data"][keep, i, :].T
                    r[a] = [
                        dict(
                            **measure(v - y[keep]),
                            shift=float(np.mean(abs(v - vals[0]))),
                        )
                        for v in vals
                    ]
    save("point-errors.json", results)


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        compare()
    elif sys.argv[1] == "survey":
        survey()
    else:
        for a in ("prior", "corridor"):
            replay(sys.argv[1], a)
