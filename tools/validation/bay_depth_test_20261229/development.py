"""Verify the proposed storage and tidal changes on development cases exclusively."""

import numpy as np

from launches import DEV, TRACE, content, read, save
from score import BANDS, labels, load, measures, timestamp, vrow


def main():
    proof = read("mechanism.json")
    assert tuple(proof) == DEV
    controls = {
        (q["case"], q["index"], q["band"]): q
        for q in read("transfer.json")["rows"]
        if q["case"] in DEV
    }
    rows = []
    for c in DEV:
        p = load(c, "nominal")
        with np.load(TRACE / ("alternative-" + c + ".npz")) as z:
            fields = dict(z)
        assert content(fields) == proof[c]["predictions"]
        np.testing.assert_allclose(fields["control"], p["main"], atol=0.00001)
        y, _, names = labels(c)
        t = timestamp(c)
        h = np.arange(1, len(t) + 1) / 4.0
        for band, (lo, hi) in BANDS.items():
            observed = np.isfinite(y) & ((h > lo) & (h <= hi))[:, None]
            stats = measures(fields, y, observed)
            for j in np.flatnonzero(observed.sum(0) >= 24):
                prior = controls[c, j, band]
                assert (
                    prior["n"] == observed[:, j].sum() and prior["station"] == names[j]
                )
                rms = vrow(stats, j, 0)
                np.testing.assert_allclose(
                    prior["rms"]["main"], rms["control"], atol=0.00001
                )
                row = {
                    "case": c,
                    "band": band,
                    "index": int(j),
                    "station": names[j],
                    "n": prior["n"],
                    "rms": rms,
                }
                for tag in ("archive", "fade", "ramp"):
                    if tag in prior["rms"]:
                        rms[tag] = prior["rms"][tag]
                if "qual" in prior:
                    row.update(qual=prior["qual"], strict=prior["strict"])
                if j == 6:
                    row["bias"] = vrow(stats, j, 1)
                    support = np.flatnonzero(observed[:, j])
                    span = np.flatnonzero((h > lo) & (h <= hi))
                    interior = support[(support > span.min()) & (support < span.max())]
                    interior = interior[
                        np.isfinite(y[interior - 1, j] + y[interior + 1, j])
                    ]
                    row["triples"] = len(interior)
                    row["scale"] = {
                        tag: [
                            float(
                                np.mean((x[support, j] - a * y[support, j]) ** 2) ** 0.5
                            )
                            for a in (0.97, 1.03)
                        ]
                        for tag, x in fields.items()
                    }
                    row["clock"] = {
                        tag: [
                            float(
                                np.mean((x[interior, j] - y[interior + a, j]) ** 2)
                                ** 0.5
                            )
                            for a in (-1, 0, 1)
                        ]
                        for tag, x in fields.items()
                    }
                rows.append(row)
    save("development", {"rows": rows})


if __name__ == "__main__":
    main()
