"""Do conditional observation ranges affect the weekly temperature conclusions?"""

import sys

import mt_data
import numpy as np

from tg_data import MT, SITES, check, read, save
from tg_forecast import KEYS, block, score


def threshold(group, k, offset):
    # Below Thermalito in late May and June only.
    x = (slice(0, 22), 5)
    dates = group["days"][:22]
    lo = group["target"][x][..., 0] + offset
    hi = group["target"][x][..., 1] + offset
    ok = group["valid"][x]
    warm = lo > 20 + 1e-10
    sure = warm | (hi <= 20 + 1e-10)
    p = group["pred"][k][x] > 20 + 1e-10
    active = ok & sure
    any_active = active.all(-1)
    joint = any_active & p.any(-1) & warm.any(-1)
    first = (p.argmax(-1) - warm.argmax(-1))[joint]
    duration = (p.sum(-1) - warm.sum(-1))[any_active]
    gap = ~group["eligible"][x]
    return {
        "n": ok.sum(),
        "dates": len(np.unique(dates[ok])),
        "warm_dates": len(np.unique(dates[active & warm])),
        "ambiguous": (ok & ~sure).sum(),
        "warm": (active & warm).sum(),
        "hit": (active & p & warm).sum(),
        "miss": (active & ~p & warm).sum(),
        "false": (active & p & ~warm).sum(),
        "correct_cool": (active & ~p & ~warm).sum(),
        "miss_extra": (active & gap & ~p & warm).sum(),
        "complete": any_active.sum(),
        "onsets": joint.sum(),
        "onset_error_days": first.tolist(),
        "duration_error_days": duration.tolist(),
    }


def support(group):
    n = group["valid"]
    exact = group["eligible"]
    dates = group["days"]
    raw = group["missing"]
    hist = group["complete_hist"][..., None]
    clean = group["strict_target"]
    return {
        "n": n.sum(),
        "exact": exact.sum(),
        "day14": n[..., -1].sum(),
        "issues": group["ready"].sum(),
        "history_only": (n & ~hist & clean).sum(),
        "target_only": (n & hist & ~clean).sum(),
        "neither_full": (n & ~hist & ~clean).sum(),
        "missing_final": (n & raw[..., None]).sum(),
        "sites": {
            s: {
                "n": a.sum(),
                "dates": len(np.unique(dates[a])),
                "day14": a[:, -1].sum(),
            }
            for s, a in zip(SITES, n.transpose(1, 0, 2), strict=True)
        },
    }


def evaluate(y):
    check("pre")
    groups, late = block(y)
    scores = {key: score(b) for key, b in groups.items()}
    trial = mt_data.read(f"forecast-{y}", MT)
    for k, prior in {
        "blend": "blend",
        "last_week": "week",
        "median": "seven_cycle",
        "aligned": "aligned",
    }.items():
        np.testing.assert_allclose(
            scores["complete"][k]["equal"],
            trial["scores"][prior]["equal"],
            atol=1e-10,
            rtol=0,
        )
    active = support(groups["complete"])
    assert active["n"] == trial["support"]["n"]
    if y == 2023:
        k = min(KEYS, key=lambda key: scores["both"][key]["equal"])
        save(
            "chosen",
            {"year": y, "choice": k, "candidates": KEYS, "scores": scores["both"]},
            True,
        )
    selected = read("chosen")["choice"]
    limits = {
        name: {
            kind: {
                k: threshold(b, k, d)
                for k in dict.fromkeys(["blend", "last_week", "median", selected])
            }
            for d, kind in ((-0.3, "cool"), (0, "base"), (0.3, "warm"))
        }
        for name, b in groups.items()
    }
    summary = {name: support(b) for name, b in groups.items()}
    save(
        f"weeks-{y}",
        {
            "choice": selected,
            "late": late,
            "scores": scores,
            "support": summary,
            "thresholds": limits,
        },
        True,
    )
    print(y, selected, {k: round(v["equal"], 4) for k, v in scores["both"].items()})
    print({key: d["n"] for key, d in summary.items()})


if __name__ == "__main__":
    if sys.argv[1:] == ["select"]:
        evaluate(2023)
    elif sys.argv[1:] == ["check"]:
        for year in (2023, 2024, 2026):
            evaluate(year)
    else:
        raise RuntimeError("select or check")
