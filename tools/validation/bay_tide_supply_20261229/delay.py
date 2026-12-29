"""Earlier virtual receipts, with independent scale perturbations after forecast."""

import sys

import numpy as np

from envelope import ROOT, predict, read
from port import CASES, ST, content, inputs, save, sources

DIR = ST / "delay"


def generate():
    DIR.mkdir(exist_ok=True)
    allp = {}
    for c in CASES:
        t, y, names = inputs(c)
        with np.load(ROOT / (c + ".npz")) as z:
            old = dict(z)
        assert content(old) == read("envelope-predictions")[c]["forecast"]
        frames = {"time": old["time"]}
        for lag in (0, 1, 6, 24):
            for name in read("port-predictions")[c]["eligible"]:
                j = names.index(name)
                a = y[:, j].copy()
                cutoff = t[-1] - 3600 * lag
                a[t > cutoff] = np.nan
                valid = np.isfinite(a) & (t > t[-1] - 7 * 86400.0)
                if (
                    len(np.unique((cutoff - t[valid]) // 3600)) < 126
                    or t[valid][-1] < cutoff - 10800
                ):
                    continue
                out = predict(t, old["time"], a)
                for tag in ("tied_agreed", "tied_agreed_range"):
                    if lag == 0:
                        np.testing.assert_allclose(out[tag], old[tag][:, j])
                    frames.setdefault(tag + str(lag), np.full((1344, 43), np.nan))[
                        :, j
                    ] = out[tag]
                frames.setdefault("hold" + str(lag), np.full((1344, 43), np.nan))[
                    :, j
                ] = a[valid][-1]
        allp[c] = content(frames)
        np.savez(DIR / (c + ".npz"), **frames)
    save("delay-predictions", allp)


def score():
    reports = []
    for c in CASES:
        with np.load(DIR / (c + ".npz")) as z:
            p = dict(z)
        assert content(p) == read("delay-predictions")[c]
        _, _, f, g = sources(c)
        with np.load(f) as z:
            y = z["actual"]
            assert np.array_equal(p["time"], z["t"])
        with np.load(g) as z:
            base = z["y"]
        for r in read("envelope")["rows"]:
            if r["case"] != c or r["band"] != "whole" or not r["fit"]:
                continue
            j = r["index"]
            ok = np.isfinite(y[:, j])
            assert ok.sum() == r["n"]
            for lag in (0, 1, 6, 24):
                if not np.isfinite(p["hold" + str(lag)][0, j]):
                    continue
                a = {
                    tag: p[tag + str(lag)][ok, j]
                    for tag in ("hold", "tied_agreed", "tied_agreed_range")
                }
                a["base"] = base[ok, j]
                errors = {
                    tag: [
                        float(np.mean((x - y[ok, j] * k) ** 2) ** 0.5)
                        for k in (0.97, 1.0, 1.03)
                    ]
                    for tag, x in a.items()
                }
                reports.append(
                    {
                        "case": c,
                        "index": j,
                        "lag": lag,
                        "n": r["n"],
                        "strict": r.get("strict"),
                        "qual": r.get("qual"),
                        "errors": errors,
                    }
                )
    save("delay", {"rows": reports})


if __name__ == "__main__":
    if len(sys.argv) == 1:
        generate()
    else:
        score()
