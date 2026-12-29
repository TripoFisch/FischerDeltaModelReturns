"""A week of thermal conditions as a joint forecast at one gauge.

Weeks overlap. Each row is one gauge and start. No catch or fish presence
is observed, and none is inferred. These are the project's existing
temperature windows.
"""

import numpy as np
from climate_score import load_year
from temperature_ranges import limits
from weather_reproduce import ROOT, put, YEARS, DAY

BANDS = limits()
BASE = ("hold", "solar", "seasonal", "weather")
MODES = ("weather", "pooled", "independent", "local", "mixed", "signed")


def inside(samples, a, b):
    return (samples >= a) & (samples <= b)


def ensemble(prediction, errors, a, b):
    ok = inside(prediction + errors, a, b)
    obs = ok.mean(0)
    return np.array([obs.sum(), np.mean(~ok.all(1))]), 1.0 - obs.prod()


def score(truth, methods):
    days, excursions = truth.T
    out = {}
    for name, vals in methods.items():
        x, probability = np.asarray(vals).T
        delta = x - days
        assert (probability >= 0.0).all() and (probability <= 1.0).all()
        out[name] = dict(
            days=x.mean(),
            mae=np.mean(abs(delta)),
            bias=delta.mean(),
            outside=probability.mean(),
            brier=np.mean((probability - excursions) ** 2),
        )
    return dict(n=len(days), actual=days.mean(), outside=excursions.mean(), results=out)


def analyze(clock, p, y, lo, hi, bounds):
    # daily issued forecasts, seven leads including both edges
    allweeks = {}
    z = p[:, :, lo:hi]
    complete = np.isfinite(y[:, :, lo:hi]).all(2) & np.isfinite(z).all((2, 3))
    target = y[:, :, lo:hi][complete]
    assert len(target) > 0 and target.shape[1] == 7
    start, gauge = np.where(complete)
    obs = y[:, :, lo:hi]
    errors = obs - z[..., 3]
    cases = []
    for i, j in zip(start, gauge, strict=True):
        elapsed = clock + hi * DAY
        valid = (elapsed < clock[i]) & (elapsed >= clock[i] - 56 * DAY)
        available = complete & valid[:, None]
        if available[:, j].sum() < 20 or available.sum() < 60:
            continue
        assert np.max(elapsed[valid]) < clock[i]
        r = errors[available]
        local = errors[available[:, j], j]
        assert r.shape[1] == local.shape[1] == 7
        prediction = z[i, j, :, 3]
        item = {}
        for species, (a, b) in bounds.items():
            full, _ = ensemble(prediction, r, a, b)
            shared, ind = ensemble(prediction, np.vstack((r, -r)), a, b)
            solo, _ = ensemble(prediction, np.vstack((local, -local)), a, b)
            on = inside(prediction, a, b)
            actual = inside(obs[i, j], a, b)
            item[species] = [
                [actual.sum(), int(not actual.all())],
                [on.sum(), int(not on.all())],
                shared,
                [shared[0], ind],
                solo,
                0.5 * (shared + solo),
                full,
            ]
        cases.append((i, j, len(r), len(local), item))
    paired = {}
    for species, (a, b) in bounds.items():

        def simple(values):
            ok = inside(values, a, b)
            return np.column_stack([ok.sum(1), ~ok.all(1)])

        allweeks[species] = score(
            simple(target),
            {name: simple(z[complete][:, :, j]) for j, name in enumerate(BASE)},
        )
        ar = np.array([item[species] for *_, item in cases], dtype=float)
        assert np.allclose(ar[:, 2, 0], ar[:, 3, 0])
        paired[species] = score(
            ar[:, 0], {k: ar[:, j + 1] for j, k in enumerate(MODES)}
        )
    return dict(
        possible=int(np.prod(complete.shape)),
        covered=len(target),
        supported=len(cases),
        by_site=np.bincount([j for _, j, *_ in cases], minlength=6).tolist(),
        allweeks=allweeks,
        paired=paired,
    )


def main():
    output = {}
    for y in YEARS:
        names, groups, _, base, obs = load_year(y)
        with np.load(ROOT / f"heat-air-{y}.npz") as z:
            assert names == list(z["names"])
            pred = np.concatenate(
                (
                    base[..., 0].mean(3)[..., None],
                    base[..., 5].mean(3)[..., None],
                    z["forecast"][0],
                ),
                axis=-1,
            )
            for group, sites in groups.items():
                ix = [names.index(s) for s in sites]
                for j in (0, 1):
                    report = analyze(
                        z["times"],
                        pred[:, ix],
                        z["truth"][:, ix],
                        j * 7,
                        j * 7 + 7,
                        BANDS,
                    )
                    report["sites"] = sites
                    output[f"{y}-{group}-{j + 1}"] = report
    put("weekly-exposure.json", output)
    print(
        "weeks",
        sum(v["covered"] for v in output.values()),
        sum(v["supported"] for v in output.values()),
    )
    for category, modes in (("allweeks", BASE), ("paired", MODES)):
        rows = [s for v in output.values() for s in v[category].values()]
        for mode in modes:
            q = []
            for metric in ("mae", "brier"):
                base = "seasonal" if category == "allweeks" else "weather"
                q.append(
                    [
                        round(
                            sum(v["n"] * v["results"][mode][metric] for v in rows)
                            / sum(v["n"] for v in rows),
                            6,
                        ),
                        sum(
                            v["results"][mode][metric] < v["results"][base][metric]
                            for v in rows
                        ),
                    ]
                )
            print(category, mode, q)
        if category == "paired":
            for k0 in ("independent", "local", "mixed", "signed"):
                print(
                    k0,
                    sum(
                        v["results"]["pooled"]["brier"] < v["results"][k0]["brier"]
                        for v in rows
                    ),
                )


if __name__ == "__main__":
    main()
