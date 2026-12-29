"""Join observed archives only to forecast arrays having the registered clock and hash."""

import json
from pathlib import Path

import numpy as np

from catalog import LATER, NF, SRC, TRACE, content, read
from freeze import SCENARIOS

LEADS = {
    "first": (0, 96),
    "five": (0, 480),
    "week2": (672, 1344),
    "d14": (1248, 1344),
    "whole": (0, 1344),
}
DELAY = [
    "hold",
    "mean",
    "basic",
    "product",
    "tied",
    "uniform",
    "travel",
    "compound",
    "center",
    "combined",
    "robust",
    "longProduct",
]
PHASE = ["hold", "mean", "basic", "product", "productCenter", "tied"]


def compact(key, payload):
    Path(key + ".json").write_text(
        json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n"
    )


def forecast(c, k, source, seals):
    with np.load(TRACE / f"{c}-{k}.npz") as z:
        p = dict(z)
    meta = seals[c][k]
    assert content(p) == meta["hash"]
    q = source["end"] - (3600 if k == "utc7" else 0)
    t = p.pop("time")
    np.testing.assert_array_equal(t, q + 900 * np.arange(1, NF + 1))
    assert (
        meta["last"] == q - 900 * SCENARIOS[k]
        and meta["first"] == t[0]
        and meta["last"] < t[0]
    )
    return p


def measured(c, source):
    with np.load(LATER / f"{c}.npz") as z:
        v = dict(z)
    assert content(v) == source["target"]
    assert np.array_equal(v["y"], v["u"], equal_nan=True)
    np.testing.assert_array_equal(v["t"], source["end"] + 900 * np.arange(1, NF + 1))
    return v["y"]


def score(pred, y, start, stop):
    x = y[start:stop]
    ok = np.isfinite(x)
    n = ok.sum(0)
    hr = ok.reshape((-1, 4, len(SRC))).any(1).sum(0)
    rms = {}
    bias = {}
    for tag, value in pred.items():
        error = np.where(ok, value[start:stop] - x, 0.0)
        rms[tag] = np.sqrt(np.sum(error**2, axis=0) / np.maximum(1, n))
        bias[tag] = np.sum(error, axis=0) / np.maximum(1, n)

    def clean(vals, j):
        return {k: round(float(z[j]), 5) for k, z in vals.items() if np.isfinite(z[j])}

    for j in np.flatnonzero(n >= 24):
        j = int(j)
        scores = clean(rms, j)
        if scores:
            assert "hold" in scores and "basic" in scores
            yield j, int(n[j]), int(hr[j]), scores, clean(bias, j)


def main():
    catalog = read("catalog.json")
    seals = read("freeze.json")["cases"]
    core = []
    delays = []
    hours = []
    gaps = []
    signed = []
    for c, s in catalog["cases"].items():
        first = forecast(c, "full", s, seals)
        y = measured(c, s)
        for j, tag in enumerate(SRC):
            count = int(np.sum(np.isfinite(y[:, j])))
            available = "basic" in first and np.isfinite(first["basic"][0, j])
            if count < 24 or not available:
                gaps.append([c, tag, count, bool(available)])
        for cut in SCENARIOS:
            fields = first if cut == "full" else forecast(c, cut, s, seals)
            for band, (lo, hi) in LEADS.items():
                if cut != "full" and band not in ("five", "whole"):
                    continue
                for j, n, hr, rms, bias in score(fields, y, lo, hi):
                    if cut == "full":
                        core.append(
                            {
                                "issue": c,
                                "index": j,
                                "band": band,
                                "n": n,
                                "hours": hr,
                                "rms": rms,
                            }
                        )
                        if band in ("whole", "five"):
                            signed.append([c, j, band, bias])
                    elif cut.startswith("phase"):
                        hours.append([c, j, band, n, cut, *[rms.get(k) for k in PHASE]])
                    else:
                        delays.append(
                            [c, j, band, n, cut, *[rms.get(k) for k in DELAY]]
                        )
    compact("review", {"stations": SRC, "rows": core, "gaps": gaps})
    compact("bias", {"columns": ["issue", "index", "band", "errors"], "rows": signed})
    hdr = ["issue", "index", "band", "n", "cut"]
    compact("variations", {"header": hdr + DELAY, "rows": delays})
    compact("hourly", {"header": hdr + PHASE, "rows": hours})


if __name__ == "__main__":
    main()
