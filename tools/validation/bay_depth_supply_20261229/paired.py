"""Check hashes and station clocks first, then evaluate the frozen views of supply."""

import json
from pathlib import Path

import numpy as np
from frozen import CUTS
from launches import DATES, DEV, TRACE, VAL, content, read
from score import BANDS, labels, load, measures, timestamp, vrow

from forecast import CASES

PRIOR = VAL / "bay_depth_test_20261229"


def compact(name, records):
    Path(name + ".json").write_text(
        json.dumps(records, separators=(",", ":"), allow_nan=False) + "\n"
    )


def inputs(c, case):
    cut = case if case in CUTS else "nominal"
    clock = timestamp(c)
    before = load(c, cut)
    x = {}
    for mode in ("gauge", "hydraulic") if case in CUTS else ("hydraulic",):
        receipt = read(mode + ".json")["forecasts"][c][case]
        assert receipt["end"] == clock[0] - 900 * (1 + CUTS[cut])
        with np.load(TRACE / f"{mode}-{c}-{case}.npz") as z:
            p = dict(z)
        assert content(p) == receipt["sha"]
        np.testing.assert_array_equal(p.pop("utc"), clock)
        x.update(p)
    if case in CUTS:
        for tag in ("main", "fade"):
            np.testing.assert_allclose(x[tag], before[tag], atol=1.0e-6)
    for name in ("point", "recent", "mean25", "exact", "base"):
        x[name] = before[name]
    return x


def audit():
    previous = read(PRIOR / "transfer.json")["rows"]
    lookup = {(p["case"], p["index"], p["band"]): p for p in previous}
    trial = {
        (p["case"], p["index"], p["band"]): p
        for p in read(PRIOR / "development.json")["rows"]
    }
    records = []
    tests = []
    columns = None
    for c in DATES:
        ts = timestamp(c)
        lead = (ts - ts[0]) / 3600 + 0.25
        for case in CASES:
            predictions = inputs(c, case)
            y, held, names = labels(c)
            for band, (start, end) in BANDS.items():
                # Keep the full nominal horizon including the shorter November start.
                if case != "nominal" and band not in ("whole", "five", "week2"):
                    continue
                mask = ((lead > start) & (lead <= end))[:, None] & np.isfinite(y)
                allv = measures(predictions, y, mask)
                count = mask.sum(axis=0)
                for j in np.flatnonzero(count >= 24):
                    j = int(j)
                    prior = lookup[c, j, band]
                    assert names[j] == prior["station"] and prior["n"] == count[j]
                    ref = prior["rms"]
                    assert np.isfinite(held[j]) == ("archive" in ref)
                    current = vrow(allv, j, 0)
                    if case == "nominal":
                        for key, r in current.items():
                            if key in ref:
                                assert abs(ref[key] - r) < 0.0001
                        if c in DEV:
                            assert (
                                abs(
                                    current["product"]
                                    - trial[c, j, band]["rms"]["product"]
                                )
                                < 0.0001
                            )
                        row = {
                            "case": c,
                            "index": j,
                            "band": band,
                            "n": prior["n"],
                            "rms": ref | current,
                        }
                        if "qual" in prior:
                            assert c in DEV and band != "d14"
                            row["qual"] = prior["qual"]
                        if band == "whole":
                            row["bias"] = vrow(allv, j, 1)
                        records.append(row)
                    else:
                        if columns is None:
                            columns = [
                                "main",
                                "fade",
                                "pulse",
                                "retained",
                                "slow",
                                "fast",
                                "wrong",
                                "through",
                                "earlier",
                                "arrival",
                                "front",
                                "split",
                                "splitNoTide",
                                "splitUniform",
                                "splitDay",
                                "split5",
                                "splitShrink",
                                "splitDiverge",
                                "splitOpposite",
                                "point",
                                "moving",
                                "recent",
                                "mean25",
                            ]
                        tests.append(
                            [c, j, band, case, *[current.get(k) for k in columns]]
                        )
    assert len(lookup) == len(records)
    compact("paired", {"names": names, "rows": records})
    compact(
        "challenge",
        {"header": ["case", "index", "band", "cut", *columns], "rows": tests},
    )


if __name__ == "__main__":
    audit()
