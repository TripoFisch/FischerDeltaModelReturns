"""Return the outlet response test to the previous Delta development dates."""

import sys
from pathlib import Path

import numpy as np

from collect_source import save
from freeze_source import verify

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent / "bay_heatwaves_20261229")
)
from archive_hw import paired, scenarios
from background_hw import base_rates, middle, response
from score_hw import compare, grade, summarize
from stores import init


def mean(z):
    return np.nansum(z, axis=-1) / np.maximum(1, np.isfinite(z).sum(-1))


def fraction(a, b):
    return np.divide(a, b, out=np.zeros_like(a), where=b > 0)


def trial(x, base):
    h = x["history"]
    z = init(x)[0]
    held = h[:, :, -1:]
    delta = held - x["ref"][..., 1].mean(-1)
    direct = held - base.mean(-1)
    diff = np.diff(h, axis=-1)
    valid = (np.isfinite(h).sum(-1) >= 10) & (np.isfinite(diff).sum(-1) >= 7)
    scale = mean(z) ** 2
    weight = fraction(scale, 14 * mean(diff**2) + scale)
    span = np.where(valid & x["active"], weight, 0.0)[:, :, None, None]
    for k, v in (
        ("daily", direct[..., None]),
        ("seasonal_part", delta[..., None]),
        ("slow", response(x) * mean(z)[:, :, None, None]),
    ):
        yield k, base + span * np.nan_to_num(v)
    r, _f, _age = base_rates(x)
    for d in (1, 3, 7):
        harmonic = h - z
        restored = harmonic[:, :, d:] + r[:, None] ** d * z[:, :, :-d]
        target = h[:, :, d:]
        a = (target - h[:, :, :-d]) ** 2
        b = (target - restored) ** 2
        keep = (np.isfinite(b).sum(-1) >= 5) & x["active"]
        coeff = np.where(keep, fraction(mean(b), mean(a + b)), 0.0)
        yield (
            f"recent{d}",
            base + coeff[:, :, None, None] * np.nan_to_num(delta[..., None]),
        )


def run():
    verify()
    rows = {}
    for y, s, x in scenarios():
        prev = middle(x)
        ref = paired(prev, x["truth"])
        for name, a in trial(x, prev):
            detail, _, _ = grade(y, s, x, name, a, ref)
            for score in detail.values():
                score["checks"]["hold"] = compare(score["hold"], score[name])
            rows.setdefault(name, {}).update(detail)
    totals = {}
    for k, v in rows.items():
        tables = totals[k] = summarize(k, v)
        for z in tables.values():
            z["relative_to_three"] = 100 * (z["whole"][k] / z["whole"]["previous"] - 1)
        print(
            k,
            [
                (
                    round(float(z["relative_to_three"]), 2),
                    int(z["passes"]["previous"]),
                    z["all_safe"],
                )
                for z in tables.values()
            ],
        )
    save("delta-details.json", rows)
    save("delta-summary.json", totals)


if __name__ == "__main__":
    run()
