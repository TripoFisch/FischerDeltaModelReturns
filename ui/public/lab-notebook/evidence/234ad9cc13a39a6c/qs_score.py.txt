"""Preserve the previous comparison and challenge held research forecasts."""

import sys

import numpy as np
from mt_compare import compare, mixed
from tg_data import SITES

from qs_lineage import assemble, lineage
from qs_measure import diagnose
from qs_predict import METHODS, PANELS, experiment
from qs_source import HERE, TG, digest, read, save


def warning(t, p, issue, stress=0):
    # Water below Thermalito Afterbay in the original May–June starts only.
    days = issue[:22, None] + np.arange(7, 15) * 86400
    ok = mixed(t, p)[:22, 5]
    hot = (t[:22, 5] + stress) > 20 + 1e-10
    score = {}
    for k, v in p.items():
        flag = v[:22, 5] > 20 + 1e-10
        complete = ok.all(-1)
        timing = complete & flag.any(-1) & hot.any(-1)
        score[k] = {
            "hit": (ok & hot & flag).sum(),
            "miss": (ok & hot & ~flag).sum(),
            "false": (ok & ~hot & flag).sum(),
            "quiet": (ok & ~hot & ~flag).sum(),
            "warm_error": (flag.sum(-1) - hot.sum(-1))[complete],
            "first_error": (flag.argmax(-1) - hot.argmax(-1))[timing],
        }
    return {
        "n": ok.sum(),
        "days": len(np.unique(days[ok])),
        "warm": (ok & hot).sum(),
        "warm_days": len(np.unique(days[ok & hot])),
        "scores": score,
    }


def cross(p, obs):
    h = obs["prior"][:22, 5]
    d = obs["quarter"][:22, 5]
    valid = np.isfinite(h)
    dense = np.isfinite(d)
    previous = mixed(obs["prior"], p["prior"])[:22, 5]
    past = mixed(obs["quarter"], p["quarter"])[:22, 5]
    misses = previous & (h > 20 + 1e-10) & (p["prior"]["median"][:22, 5] <= 20 + 1e-10)
    hot = d > 20 + 1e-10
    return {
        "common": (valid & dense).sum(),
        "hourly_misses": misses.sum(),
        "verified": (misses & dense & hot).sum(),
        "unmeasured": (misses & ~dense).sum(),
        "contradicted": (misses & dense & ~hot).sum(),
        "unscored_dense_hot": (hot & ~previous).sum(),
        "new_matched": (past & ~previous).sum(),
        "hourly_cool_dense_hot": (hot & valid & (h <= 20 + 1e-10)).sum(),
    }


def evaluate(y):
    source = assemble(y)
    diagnose(y, source)
    p, targets, test = experiment(y, source)
    report = {}
    for case, obs in targets.items():
        panels = {}
        for name in PANELS:
            t = obs[name]
            f = p[name]
            ok = mixed(t, f)
            days = test["launch"][:, None] + np.arange(7, 15) * 86400
            panel = {
                "n": ok.sum(),
                "measurements": np.isfinite(t).sum(),
                "day14": ok[:, :, -1].sum(),
                "filled": (ok & test["added_histories"][..., None]).sum()
                if name == "restored"
                else 0,
                "by_site": {
                    s: {
                        "n": a.sum(),
                        "day14": a[:, -1].sum(),
                        "dates": len(np.unique(days[a])),
                    }
                    for s, a in zip(SITES, ok.transpose(1, 0, 2), strict=True)
                },
                "scores": compare(t, f),
                "spring": warning(t, f, test["launch"]),
                "cool": warning(t, f, test["launch"], -0.3),
            }
            panels[name] = panel
        report[case] = {"panels": panels, "link": cross(p, obs)}
    baseline = read(f"weeks-{y}", TG)["scores"]["complete"]
    current = report["base"]["panels"]
    for k, prior in (("blend", "blend"), ("median", "median"), ("week", "last_week")):
        np.testing.assert_allclose(
            current["prior"]["scores"][k]["equal"],
            baseline[prior]["equal"],
            atol=1e-10,
            rtol=0,
        )
    scores = {k: v["equal"] for k, v in current["quarter"]["scores"].items()}
    if y == 2023:
        names = [k for k in METHODS if scores[k] is not None]
        choice = min(names, key=lambda k: scores[k]) if names else None
        lock = {
            p.name: digest(p)
            for p in sorted(HERE.glob("*.py"))
            if p.name.startswith("qs_")
        }
        save(
            "chosen",
            {"files": lock, "years": [2023], "choice": choice, "scores": scores},
            True,
        )
    else:
        for name, h in read("chosen")["files"].items():
            assert digest(HERE / name) == h
    info = {k: v for k, v in test.items() if k not in ("added_histories", "launch")}
    save(f"forecast-{y}", {"masked": info, "results": report}, True)
    print(y, {k: v["n"] for k, v in current.items()}, scores)


def main():
    lineage()
    evaluate(2023)
    if sys.argv[1:] == ["later"]:
        for y in (2024, 2026):
            evaluate(y)
    else:
        assert sys.argv[1:] == ["select"]


if __name__ == "__main__":
    main()
