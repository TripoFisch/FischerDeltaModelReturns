"""Keep the original eligibility mask and enforce paired windows for all response kernels."""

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

BANDS = ("all", "changes", "days_8_14")
MODES = ("instant", "quarter", "hour", "lag")
METHODS = ("hold", "physical", "pair", "serial_mean")


def inspect(folder):
    raw = read(folder, "changeresponse")
    base = load(ROOT / "changeforcing.json")
    out = {}
    for h in ("0", "4"):
        runs = {m: {"methods": list(METHODS), "issues": {}} for m in MODES}
        for d, rec in raw["issues"].items():
            for v in runs.values():
                v["issues"][d] = {"scores": {}}
            for name, options in rec["sites"].items():
                before = base["issues"][d]["sites"][name][h]
                y = options[h]
                for b in BANDS:
                    n, *scores = y["original"][b]
                    assert n == before[b][0] and all(
                        abs(before[b][i] - p) < 1e-8
                        for i, p in zip((2, 4, 6, 7), scores, strict=True)
                    )
                    z = y["instant"][b]
                    assert 0 <= n - z[0] <= 4 and z[0] > 0
                    if b == "days_8_14":
                        assert z[0] == n
                    for m in MODES:
                        test = y[m][b]
                        assert (
                            z[0] == test[0] == options["0"][m][b][0] and len(test) == 5
                        )
                        assert abs(z[1] - test[1]) < 1e-9 and all(
                            math.isfinite(v) and v >= 0 for v in test
                        )
                        runs[m]["issues"][d]["scores"][name.removeprefix("cdec:")] = y[
                            m
                        ]
        out[h] = {}
        for group in CLUSTERS:
            table = out[h][group] = {}
            for m, v in runs.items():
                rows = table[m] = {}
                for b in BANDS:
                    scores = group_stats(v, group, b)
                    assert len(scores["launch"]) == 7
                    rows[b] = {
                        "n": scores["n"],
                        "scores": scores["mean"],
                        "launch": scores["launch"],
                        "site": scores["site"],
                        "joint": contrast(
                            scores, "serial_mean", "physical", "pair", "hold"
                        ),
                        "uncertainty": {
                            k: difference(scores, "serial_mean", k) for k in METHODS[:3]
                        },
                    }
    out["stable_mean"] = all(
        out[h][g][m][b]["joint"]["mean"] < 0
        for h in ("0", "4")
        for g in ("earlier", "additional")
        for m in MODES
        for b in BANDS
    )
    return out


if __name__ == "__main__":
    close("changeresponse", inspect)
