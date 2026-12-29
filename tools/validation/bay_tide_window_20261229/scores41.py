"""Evaluate saved station arrays with identical clocks, masks and comparator support."""

import csv

import numpy as np

from width41 import check, readcase
from window41 import (
    BANDS,
    C40,
    DATES,
    FORE,
    KEYS,
    LAGS,
    RECENT,
    SRC,
    checksum,
    load,
    offset,
    verify,
)

HYD = ("hydro", "smooth", "gauge", "quarter", "model", "echo", "lag")
WAVE = (
    "smooth",
    "direct",
    "echo",
    "early",
    "wrong",
    "guard",
    "lag",
    "fixed",
    "invert",
    "last",
    "strict",
)


def scored(c, j, y, one, two, ref, prior):
    x = y["y"][:, j]
    supported = np.isfinite(one["smooth"][0, j])
    for band, (a, b) in BANDS.items():
        obs = x[a:b]
        use = np.isfinite(obs)
        count = int(use.sum())
        row = [c, SRC[j], band, len(obs), count, int(supported)]
        if not supported or count < 24:
            yield row + [""] * (len(KEYS) + len(HYD) + 4)
            continue
        key = c, j, band
        earlier = ref[key]
        assert earlier["n"] == count
        target = obs[use]

        def rms(v, a=a, b=b, use=use, target=target):
            err = v[a:b, j][use] - target
            assert np.isfinite(err).all()
            return round(float(np.sqrt(np.mean(err**2))), 6)

        gauge = [rms(one[k]) for k in KEYS]
        archived = [None] * len(HYD)

        def same(r, s):
            assert abs(r - s) < 0.0001

        same(gauge[0], earlier["rms"]["hold"])
        same(gauge[1], earlier["rms"]["direct"])
        same(gauge[2], prior[("clock", *key)]["smooth"])
        qual = earlier["rms"].get("qual")
        base = held = None
        if two is not None:
            archived = [rms(two[k]) for k in HYD]
            same(archived[1], prior[("split", *key)]["smooth"])
            base = rms(y["base"])
            same(base, earlier["rms"]["base"])
            if "archive" in earlier["rms"]:
                held = earlier["rms"]["archive"]
            if qual is not None:
                assert c in ("oct03", "oct18", "nov02") and j in (2, 3, 4, 5, 6, 8, 9)
                assert bool(earlier["core"]) == (j not in (4, 5))
        yield (
            row
            + gauge
            + archived
            + [base, held, qual, int(earlier["core"]) if qual is not None else None]
        )


def timing(c, j, y, pred):
    if not np.isfinite(pred["smooth"][0, j]):
        return
    observed = y["y"][:, j]
    for first in range(8, len(observed) - 107, 100):
        end = first + 100
        z = observed[first:end]
        count = int(np.isfinite(z).sum())
        status = "timed"
        slots = []
        if count < 80:
            status = "sparse"
        elif np.nanstd(z) < max(5.0, 0.03 * np.nanmean(z)):
            status = "weak"
        else:
            sel = LAGS[:, None] + np.arange(first, end)
            for key in WAVE:
                choices = pred[key][:, j][sel]
                if np.ptp(choices) < 1e-6:
                    status = "flat fit"
                    break
                slots.append(offset(z, choices))
        yield [c, SRC[j], first + 1, end, count, status] + (
            slots if status == "timed" else [""] * len(WAVE)
        )


def main():
    check("point.sha256")
    check("bounds.sha256")
    inputs = load("inputs.json")
    assert all(
        checksum(C40 / (k + ".json")) == v for k, v in inputs["receipts"].items()
    )
    prior = {
        (a, c, j, b): r for a, c, j, b, n, r in load(C40 / "handover.json")["rows"]
    }
    ref = {
        (r["case"], r["index"], r["band"]): r for r in load(C40 / "paired.json")["rows"]
    }
    direct = load("sealed.json")
    mixed = load("mixed.json")
    with (
        open("scores.csv", "w", newline="") as score_file,
        open("timing.csv", "w", newline="") as d,
    ):
        table = csv.writer(score_file, lineterminator="\n")
        delays = csv.writer(d, lineterminator="\n")
        table.writerow(
            [
                "case",
                "station",
                "band",
                "slots",
                "n",
                "supported",
                *KEYS,
                *["mix_" + k for k in HYD],
                "replay",
                "archived_hold",
                "qual",
                "core",
            ]
        )
        delays.writerow(["case", "station", "start", "end", "n", "status", *WAVE])
        for c in DATES:
            x, y = readcase(c, inputs["cases"][c], direct[c])
            h = None
            if c in RECENT:
                h = verify(FORE / (c + "-mixed.npz"), mixed[c]["hash"])
                np.testing.assert_array_equal(h["t"], y["t"])
            for j in range(43):
                table.writerows(scored(c, j, y, x, h, ref, prior))
                delays.writerows(timing(c, j, y, x))
    print("verified common controls", len(DATES) * len(SRC) * len(BANDS))


if __name__ == "__main__":
    main()
