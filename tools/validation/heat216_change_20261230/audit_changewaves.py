"""Reconstruct the registered scores from common-support summary rows."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import (
    CLUSTERS,
    ROOT,
    close,
    contrast,
    difference,
    group_stats,
    load,
    read,
)

REFERENCE = ("hold", "physical", "pair", "serial_mean", "water")
CANDIDATES = ("slow", "surface", "tide")
FIELDS = (*REFERENCE, *CANDIDATES)
BANDS = ("all", "changes", "days_8_14")
PEAKS = ("coincident", "magnitude", "timing", "sign", "within")


def verify(folder):
    raw = read(folder, "changewaves")
    events = load(ROOT / "changepeaks.json")
    old = load(ROOT / "changeforcing.json")
    for day, a in raw["issues"].items():
        for name, items in a["sites"].items():
            for h, p in items.items():
                ref = old["issues"][day]["sites"][name][h]
                for key, values in p["scores"].items():
                    assert len(values) == 9 and all(
                        math.isfinite(v) and v >= 0 for v in values
                    )
                    assert values[0] == ref[key][0]
                    assert all(
                        abs(values[j] - ref[key][i]) < 1e-8
                        for j, i in enumerate((2, 4, 6, 7, 8), 1)
                    )
                a0 = events["issues"][day]["sites"][name][h]["event"]
                t = p["event"]
                assert (t is None) == (a0 is None)
                if not t:
                    continue
                for b in ("type", "support", "observed_day", "largest"):
                    assert t[b] == a0[b]
                for b in (*PEAKS, "predicted_day"):
                    assert len(t[b]) == len(a0[b]) + 3
                    assert all(
                        abs(v - w) < 1e-8 for v, w in zip(t[b], a0[b], strict=False)
                    )
                assert t["timing"] == [
                    abs(t["observed_day"] - v) for v in t["predicted_day"]
                ]
                assert t["within"] == [int(t <= 1) for t in t["timing"]]
    return raw


def periods(raw, h, key, cut):
    methods = FIELDS[1:] if key in ("timing", "within") else FIELDS
    v = {"methods": methods, "issues": {}}
    for d, row in raw["issues"].items():
        rows = {}
        for name, all_values in row["sites"].items():
            p = all_values[h]
            short = name.removeprefix("cdec:")
            if key in BANDS:
                rows[short] = {key: p["scores"][key]}
            elif p["event"] and p["event"]["largest"] >= cut:
                rows[short] = {key: [1, *p["event"][key]]}
        v["issues"][d] = {"scores": rows}
    return v


def inspect(folder):
    raw = verify(folder)
    out = {}
    passes = dict.fromkeys(CANDIDATES, True)
    for h in ("0", "4"):
        out[h] = {}
        for group in CLUSTERS:
            data = out[h][group] = {}
            for tag, keys in (("regular", BANDS), ("all", PEAKS), ("half", PEAKS)):
                result = data[tag] = {}
                for b in keys:
                    src = periods(raw, h, b, 0.5 if tag == "half" else 0)
                    observed = group_stats(src, group, b)
                    x = result[b] = {
                        k: observed[k] for k in ("n", "launch", "site", "mean")
                    }
                    if b in ("sign", "within"):
                        continue
                    x["tests"] = {}
                    for name in CANDIDATES:
                        changes = contrast(observed, name, "serial_mean")
                        x["tests"][name] = {
                            "contrast": changes,
                            "paired": difference(observed, name, "serial_mean"),
                        }
                        if group == "fixed":
                            continue
                        if tag == "regular" or (tag == "half" and b == "coincident"):
                            passes[name] &= changes["mean"] <= 0
                        elif tag == "all":
                            passes[name] &= changes["mean"] < 0
    out["passes"] = passes
    return out


if __name__ == "__main__":
    close("changewaves", inspect)
