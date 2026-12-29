"""Compare the predeclared turn indicators against their actual launch masks."""

import numpy as np

from launches import DEV, TRACE, content, read, save
from score import BANDS, labels, measures, vrow


def main():
    proof = read("turn.json")
    assert tuple(proof) == DEV
    earlier = read("development.json")["rows"]
    rows = []
    scales = []
    for c in DEV:
        y, _, names = labels(c)
        h = np.arange(1, len(y) + 1) * 0.25
        for name in ("usual", "low", "high"):
            with np.load(TRACE / ("turn-" + c + "-" + name + ".npz")) as z:
                data = dict(z)
            assert content(data) == proof[c][name]["predictions"]
            for band, (lo, hi) in BANDS.items():
                valid = np.isfinite(y) & ((h > lo) & (h <= hi))[:, None]
                stats = measures(data, y, valid)
                for r in earlier:
                    if r["case"] != c or r["band"] != band:
                        continue
                    j = r["index"]
                    assert names[j] == r["station"] and valid[:, j].sum() == r["n"]
                    values = vrow(stats, j, 0)
                    if j == 6:
                        scales.append(
                            {
                                "case": c,
                                "band": band,
                                "perturbation": name,
                                "rms": values,
                            }
                        )
                    if name != "usual":
                        continue
                    np.testing.assert_allclose(
                        values["product"], r["rms"]["product"], atol=0.0001
                    )
                    row = {
                        k: v
                        for k, v in r.items()
                        if k
                        in ("case", "band", "station", "index", "n", "qual", "strict")
                    }
                    for tag in ("archive", "control", "fade", "raw", "ramp"):
                        if tag in r["rms"]:
                            values[tag] = r["rms"][tag]
                    row["rms"] = values
                    rows.append(row)
    assert len(rows) == len(earlier)
    save("turns", {"rows": rows, "scales": scales})


if __name__ == "__main__":
    main()
