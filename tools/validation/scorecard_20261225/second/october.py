"""Third fortnight. Compare the same model samples to gauge and harmonic records."""

import json
import sys
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kills
import skagit
import stage
from fdmr_plugins import open_network
from support import DATA, save, stamp, stats

DIR = DATA / "second"
START = stamp("2026-10-10")


@lru_cache(None)
def read(sid):
    data = json.loads((DIR / (sid + ".json")).read_bytes())
    points = {}
    if "features" in data:
        for row in data["features"]:
            p = row["properties"]
            if p["unit_of_measure"] != "ft^3/s":
                raise ValueError(sid)
            if p["value"] is not None:
                points[stamp(p["time"])] = float(p["value"]) * 0.028316846592
    else:
        offset = {"9444900": 1.34, "9449880": 1.34, "9445958": 1.36}.get(
            sid.split("_")[0], 0
        )
        for row in data.get("data", data.get("predictions", [])):
            if row["v"]:
                points[stamp(row["t"])] = float(row["v"]) + offset
    return sorted(points.items())


def source(src, sid, q, a, b):
    return [(t, x) for t, x in read(sid) if a <= t <= b]


def puget():
    out = {}
    with patch.dict(stage.DATES, oct=START), patch.object(stage, "source_data", source):
        for name, n, limited in [
            ("control", 0.025, ()),
            ("local", 0.031, skagit.LIMITED),
            ("global", 0.031, ()),
        ]:
            d, info = stage.build("puget-sound", "oct", n, limited)
            res = open_network.simulate(d, every=3)
            ix = (res["times"] >= START) & (res["times"] < START + 14 * 86400)
            times = res["times"][ix]
            by = {}
            for sid in stage.PS:
                obs, ref = (
                    stage.interpolate(read(s), times) for s in (sid, sid + "_tide")
                )
                m = res["stations"][sid][ix]
                ok = np.isfinite(m + obs + ref)
                if ok.sum() < 0.85 * len(ok):
                    raise ValueError((sid, ok.sum()))
                by[sid] = {
                    "model": stats(obs[ok], m[ok]),
                    "harmonic": stats(obs[ok], ref[ok]),
                }
            out[name] = {
                "stations": by,
                "forcing": info,
                "tracer": skagit.run("oct", n, limited),
            }
            print(
                name,
                [
                    (
                        k,
                        round(v["model"]["centered"], 4),
                        round(v["harmonic"]["centered"], 4),
                    )
                    for k, v in by.items()
                ],
                flush=True,
            )
    save("puget", out)


def gain(x, y):
    ok = np.isfinite(x + y)

    def slope(s):
        k = ok & (s * x > 0)
        return np.dot(x[k], y[k]) / np.dot(x[k], x[k])

    return slope(1), slope(-1)


def ny():
    out = {}
    weights = {}
    for name, opts in [
        ("cal", {"early": True}),
        ("dec", {"early": False}),
        (
            "oct",
            {
                "early": False,
                "window": ("2026-10-08", "2026-10-24"),
                "source": source,
                "current_dir": DIR,
            },
        ),
    ]:
        records = out[name] = {}
        for site, item in kills.sample(**opts).items():
            y = item["obs"][576:]
            orig, orig_core, err0, x, core, err1 = np.array(item["rows"])[576:].T
            if max(err0.max(), err1.max()) > 1e-6:
                raise ValueError("Velocity reconstruction changed the discharge")
            if name == "cal":
                weights[site] = gain(x, y)
            ebb, flood = weights[site]
            sim = x * np.where(x >= 0, ebb, flood)

            def score(v, y=y):
                return {
                    "total": stats(y, v),
                    "ebb": stats(y[y > 0], v[y > 0]),
                    "flood": stats(y[y < 0], v[y < 0]),
                    "reversed": int(np.sum(y * v < 0)),
                }

            records[site] = {
                "meta": item["meta"],
                "ebb_gain": ebb,
                "flood_gain": flood,
                "section": score(x),
                "bin_estimate": score(sim),
                "original": score(orig),
                "original_core": score(orig_core),
                "core": score(core),
            }
            print(
                name,
                site,
                ebb,
                flood,
                [
                    round(stats(y, v)["rmse"], 3)
                    for v in (orig, orig_core, x, core, sim)
                ],
                flush=True,
            )
    save("adcp", out)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {"ny": ny, "puget": puget}[arg]()
