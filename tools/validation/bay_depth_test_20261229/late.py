"""Rate every additional development arm on the sealed reference mask."""

import numpy as np

from launches import DEV, TRACE, content, read, save
from score import BANDS, labels, measures, vrow


def score():
    previous = read("development.json")["rows"]
    proof = read("transition.json")
    assert tuple(proof) == DEV
    items = []
    for c in DEV:
        with np.load(TRACE / ("transition-" + c + ".npz")) as z:
            fields = dict(z)
        assert content(fields) == proof[c]["predictions"]
        y, _, names = labels(c)
        h = np.arange(1, len(y) + 1) * 0.25
        for band, (lo, hi) in BANDS.items():
            valid = np.isfinite(y) & ((h > lo) & (h <= hi))[:, None]
            stats = measures(fields, y, valid)
            for prior in previous:
                if prior["case"] != c or prior["band"] != band:
                    continue
                j = prior["index"]
                assert valid[:, j].sum() == prior["n"] and names[j] == prior["station"]
                result = vrow(stats, j, 0)
                np.testing.assert_allclose(
                    result["product"], prior["rms"]["product"], atol=0.0001
                )
                for key in ("control", "raw", "fade", "archive", "ramp"):
                    if key in prior["rms"]:
                        result[key] = prior["rms"][key]
                row = {
                    k: v
                    for k, v in prior.items()
                    if k in ("case", "band", "station", "index", "n", "qual", "strict")
                }
                row["rms"] = result
                if j == 6:
                    row["bias"] = vrow(stats, j, 1)
                    q = valid[:, j]
                    row["scale"] = {
                        tag: [
                            float(np.mean((x[q, j] - a * y[q, j]) ** 2) ** 0.5)
                            for a in (0.97, 1.03)
                        ]
                        for tag, x in fields.items()
                    }
                items.append(row)
    assert len(items) == len(previous)
    save("late", {"rows": items})


if __name__ == "__main__":
    score()
