"""Reproduce every eligible limit from the opt-in module, then find gaps."""

import json
import numpy as np

from fdmr_plugins.river_routing.temperature_range import intervals
from temperature_ranges import HERE, issues, sun, put
from range_context import ALT, run, study


def review(year, group, names, forecast, truth, hist):
    key = ALT.index("reflected_group")
    # Reference evaluation deliberately uses separate empirical distributions.
    rows = run(forecast, truth, study.limits(), hist)
    ids, days, loc, _, _, actual, p, interval, prob = rows
    check = interval[:, key, :, 1]
    fitted = np.full((*forecast.shape[:3], 2), np.nan)
    for i, t in enumerate(sun.ISSUES):
        for d in range(14):
            fitted[i, :, d] = intervals(
                int(t),
                d + 1,
                forecast[i, :, d, 1],
                sun.ISSUES,
                forecast[:, :, d, 1],
                truth[:, :, d],
                replay=True,
            )
    supported = np.isfinite(truth) & np.isfinite(fitted[..., 0])
    assert int(supported.sum()) == len(ids)
    assert supported[ids, loc, days - 1].all()
    out = fitted[ids, loc, days - 1]
    delta = float(np.max(abs(out - check)))
    assert delta <= 1.0e-9
    hit = (out[:, 0] <= actual) & (actual <= out[:, 1])
    width = out[:, 1] - out[:, 0]

    def report(use):
        n = int(use.sum())
        if n == 0:
            return dict(n=0)
        return dict(
            n=n,
            coverage=float(hit[use].mean()),
            width=float(width[use].mean()),
            below=int(np.sum(actual[use] < out[use, 0])),
            above=int(np.sum(actual[use] > out[use, 1])),
        )

    info = dict(
        maximum=delta,
        all=report(ids >= 0),
        eligible=int(np.isfinite(truth).sum()),
        spaced=report(ids % 14 == 0),
        sites={name: report(loc == j) for j, name in enumerate(names)},
        leads={str(j): report(days == j) for j in range(1, 15)},
        blocks={str(b): report(ids // 14 == b) for b in range(11)},
    )
    scores = json.loads((HERE / "alternatives-summary.json").read_text())
    old = scores["years"][str(year)][group]["bands"]["all"]["reflected_group"][
        "seasonal"
    ]
    assert old["n"] == len(ids)
    for metric in ("width", "coverage"):
        assert abs(old[metric] - info["all"][metric]) < 1.0e-12
    print(year, group, delta, len(ids))
    return info


def run_check():
    logs = {}
    history = {}
    for y in (2023, 2024, 2026):
        names, groups, forecast, obs = issues(y)
        for label, sites in groups.items():
            ix = [names.index(s) for s in sites]
            logs[f"{y}-{label}"] = review(
                y,
                label,
                sites,
                forecast[:, ix],
                obs[:, ix],
                history.setdefault(label, []),
            )
    for k in ("sites", "leads", "blocks"):
        print(
            k,
            min(
                (r["coverage"], name, idx, r["n"])
                for name, g in logs.items()
                for idx, r in g[k].items()
                if r["n"] >= 100
            ),
        )
    put("ranges-verified.json", logs)


if __name__ == "__main__":
    run_check()
