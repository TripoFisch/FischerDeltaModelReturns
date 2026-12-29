"""Challenge each individual gauge report, leaving physical transport alone."""

from contextlib import chdir
from pathlib import Path
import os

import numpy as np

from change_skill import inputs, get, save, HERE, CASES, read, ts
from common_screen import screen
from compare_west import broad
from gauge_prediction import ALIASES, rt
from renewal import retention, adjustments, LAWS

KINDS = ("omit", "lower", "higher", "late")


def variations(t, ec, model, orig):
    yield "omit", None
    for direction, ratio in (("lower", 0.97), ("higher", 1.03)):
        yield (
            direction,
            dict(mean=orig["mean"] * ratio, variance=orig["variance"] * ratio**2),
        )
    ids = np.flatnonzero(np.isfinite(ec) & (ec > 0) & np.isfinite(model))[:-1]
    if len(ids) < 24 or t[ids[-1]] - t[ids[0]] < 18 * 3600 or t[-1] - t[ids[-1]] > 3600:
        yield "late", None
    else:
        yield "late", dict(mean=ec[ids].mean(), variance=ec[ids].var())


def predictions():
    history = read(HERE / "point-inputs.json")
    detailed = {}
    scope = read(HERE / "risk-stress-scope.json")["channels"]
    for c in CASES:
        t, issue, obs, hold, names = inputs(c)
        with get(c, "prior") as z, get(c, "quietmean") as trial:
            np.testing.assert_array_equal(z["t"], t)
            np.testing.assert_array_equal(trial["t"], t)
            base, advanced = z["y"], trial["y"]
        stats = history[c]["history"]
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            st, _ = rt.frozen(c)
        w, _, g, i, last, _, clock, gauges, _, h, raw = st
        sample = np.searchsorted(clock, t)
        stack = {k: advanced.copy() for k in LAWS}
        case = detailed[c] = {}
        assert sorted(set(g.channel_ids[k] for _, k, _ in gauges)) == scope
        for r, (label, k, _) in enumerate(gauges):
            name = ALIASES.get(label, label)
            if name not in stats:
                continue
            j = names.index(name)
            assert not 2 <= j < 10
            v = w.volume[i : last + 1, k].astype(float)
            q = w.flow[i + 1 : last + 1, k].astype(float)
            weights = retention(v, q, g.dt)
            rows = case[name] = dict(channel=g.channel_ids[k], laws={})
            for law, weight in weights.items():
                use = weight[sample - i - 1]
                stack[law][:, j] *= (
                    1.0
                    + adjustments(advanced[:100, j].mean(), stats[name])["outside"]
                    * use
                )
                results = rows["laws"][law] = {}
                for mode, x in variations(
                    clock[i - 300 : i + 1], raw[:, r], h[:, k], stats[name]
                ):
                    amp = adjustments(base[:100, j].mean(), x)["outside"] if x else 0.0
                    y = base[:, j] * (1.0 + amp * use)
                    assert np.isfinite(y).all() and min(y) >= 0
                    scores = results[mode] = {}
                    for band, (lo, hi) in ts.BANDS.items():
                        mask = (
                            (t > issue + 3600 * lo)
                            & (t <= issue + 3600 * hi)
                            & np.isfinite(obs[:, j])
                        )
                        scores[band] = (
                            ts.measure(y[mask] - obs[mask, j]) if mask.any() else None
                        )
        for key, arr in stack.items():
            np.testing.assert_array_equal(arr[:, 2:10], advanced[:, 2:10])
            assert arr.min() >= 0 and np.isfinite(arr).all()
            np.savez_compressed(HERE / (c + "-joint" + key + ".npz"), t=t, y=arr)
    save("point-stress-scores.json", detailed)
    return scope, detailed


def stress(scope, details):
    base = read(HERE / "renewal-scores.json")
    audit = {}
    for law in LAWS:
        method = law + "outside"
        records = audit[law] = {}
        for kind in KINDS:
            allrows = records[kind] = {}
            for code in scope:
                # Rescore just the target columns. No influence on other
                # stations, hydrodynamics, or the eight blind channels.
                data = {}
                for c, g in base.items():
                    case = data[c] = {}
                    for band, r in g.items():
                        rows = case[band] = r.copy()
                        for site, d in details[c].items():
                            if d["channel"] == code:
                                assert not r[site]["withheld"]
                                rows[site] = dict(
                                    r[site], estimate=d["laws"][law][kind][band]
                                )
                                rows[site][method] = rows[site]["estimate"]
                s = broad(data, method)["bands"]
                worst = max([v["worst"] for v in s.values()], key=lambda z: z[-1])
                ok = all(
                    not r["losses"]
                    and r["new"] >= r["control"]
                    and (
                        not k.startswith(("whole-", "week2-"))
                        or max(r["mean"], r["median"]) <= 1.0e-10
                    )
                    for k, r in s.items()
                )
                allrows[str(code)] = dict(
                    verified=ok,
                    worst=worst,
                    means={k: r["mean"] for k, r in s.items()},
                    wins={k: r["new"] for k, r in s.items()},
                )
            print(
                law,
                kind,
                [k for k, r in allrows.items() if not r["verified"]],
                max(r["worst"][2] for r in allrows.values()),
            )
    save("point-stress-summary.json", audit)


def check_combined():
    choices = (
        ["quietmean"] + [k + "outside" for k in LAWS] + ["joint" + k for k in LAWS]
    )
    checks = screen("stack", choices)
    data = read(HERE / "stack-scores.json")
    head = {}
    for law in LAWS:
        name = "joint" + law
        comparison = head[name] = {}
        for prior in ("quietmean", law + "outside"):
            swap = {
                c: {
                    b: {s: dict(row, prior=row[prior]) for s, row in sites.items()}
                    for b, sites in g.items()
                }
                for c, g in data.items()
            }
            test = comparison[prior] = broad(swap, name)["bands"]
            print(
                name,
                prior,
                checks[name]["safe"],
                test["whole-all"]["mean"],
                max(x["worst"][2] for x in test.values()),
            )
    save("stack-head.json", head)


if __name__ == "__main__":
    stress(*predictions())
    check_combined()
