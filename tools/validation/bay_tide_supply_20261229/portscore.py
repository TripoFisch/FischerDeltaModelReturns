"""Score original sealed forecasts with missing launch holds explicit."""

import csv
import json
from pathlib import Path

import numpy as np

from port import CASES, OLD, OUT, content, save, sources


def score():
    proof = json.loads(Path("port-predictions.json").read_text())
    rows = []
    with (OLD / "physical-matched.csv").open() as fh:
        previous = {
            (r["case"], r["station"], r["band"]): r
            for r in csv.DictReader(fh)
            if r["method"] == "base" and r["case"] in CASES
        }
    for c in CASES:
        _, _, a, b = sources(c)
        with np.load(OUT / (c + ".npz")) as z:
            fields = dict(z)
        assert content(fields) == proof[c]["forecast"]
        with np.load(a) as z:
            t, names, y, hold = z["t"], z["names"].tolist(), z["actual"], z["hold"]
        assert np.array_equal(fields.pop("time"), t)
        with np.load(b) as z:
            assert np.array_equal(z["t"], t)
            fields["base"] = z["y"]
        fields["held"] = np.broadcast_to(hold, y.shape)
        h = (t - t[0] + 900) / 3600.0
        for band, mask in {
            "whole": h <= 336,
            "five": h <= 120,
            "week2": h > 168,
        }.items():
            for j, name in enumerate(names):
                ok = mask & np.isfinite(y[:, j])
                n = int(ok.sum())
                if n < 24:
                    continue
                fit = name in proof[c]["eligible"]
                rms = {}
                for tag, x in fields.items():
                    values = x[ok, j]
                    if not fit and tag not in ("base", "held"):
                        assert np.isnan(values).all()
                        values = fields["held"][ok, j]
                    if not np.isfinite(values).all():
                        assert not np.isfinite(hold[j]) and (tag == "held" or not fit)
                        continue
                    rms[tag] = float(np.sqrt(np.mean((values - y[ok, j]) ** 2)))
                row = {
                    "case": c,
                    "station": name,
                    "index": j,
                    "band": band,
                    "n": n,
                    "fit": fit,
                    "errors": rms,
                }
                if 2 <= j < 10 and j != 7:
                    r = previous[c, name.split(" at ")[-1], band]
                    if n == int(r["n"]) and np.isclose(
                        rms["base"], float(r["before"]), rtol=1.0e-7
                    ):
                        row.update(qual=float(r["qual"]), strict=r["strict"] == "True")
                rows.append(row)
    save("port", {"rows": rows})


if __name__ == "__main__":
    score()
