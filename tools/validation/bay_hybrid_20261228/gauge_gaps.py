"""Drop data only from the point estimator. Never change evaluation support."""

from contextlib import chdir
import os
from pathlib import Path
import numpy as np

from gauge_prediction import rt, ALIASES
from change_skill import inputs, get, read, save, CASES, HERE, ts
from renewal import adjustments
from coupled_report import LAWS, weights
from compare_west import broad

TIMES = [(size, i) for size in (25, 4) for i in range(size)]


def outages():
    table = weights()
    result = {}
    counts = {}
    for c in CASES:
        t, issue, truth, hold, names = inputs(c)
        result[c] = rows = {}
        counts[c] = stats = {}
        with get(c, "prior") as z:
            y = z["y"]
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            st, _ = rt.frozen(c)
        w, _, g, i, _, _, clock, gauges, _, prior, raw = st
        history = clock[i - 300 : i + 1]
        assert history[-1] == issue and history[0] == issue - 25 * 3600
        for col, (label, k, _) in enumerate(gauges):
            name = ALIASES.get(label, label)
            j = names.index(name)
            if j not in table[c][1]:
                # Missing historical support cannot improve by deleting readings.
                continue
            channel, anchor, survival = table[c][1][j]
            rec = rows[j] = dict(channel=channel, site=name, alternatives={})
            assert channel == g.channel_ids[k] and not 2 <= j < 10
            valid = (
                np.isfinite(raw[:, col]) & (raw[:, col] > 0) & np.isfinite(prior[:, k])
            )
            assert valid.sum() == anchor["n"]
            obs = raw[:, col]
            amounts = []
            for size, idx in TIMES:
                bin_id = np.minimum(
                    size - 1, (history - history[0]) * size // (25 * 3600)
                )
                ok = np.flatnonzero(valid & (bin_id != idx))
                enough = (
                    len(ok) >= 24
                    and history[ok[-1]] - history[ok[0]] >= 18 * 3600
                    and issue - history[ok[-1]] <= 3600
                )
                if enough:
                    a = dict(mean=obs[ok].mean(), variance=obs[ok].var())
                    amounts.append(adjustments(y[:100, j].mean(), a)["outside"])
                else:
                    amounts.append(0.0)
            stats[name] = amounts
            hours = (t - issue) / 3600.0
            for law in LAWS:
                est = y[:, j, None] * (1.0 + survival[law][:, None] * np.array(amounts))
                assert np.isfinite(est).all() and np.min(est) >= 0
                score = rec["alternatives"][law] = {}
                for band, (lo, hi) in ts.BANDS.items():
                    mask = (hours > lo) & (hours <= hi) & np.isfinite(truth[:, j])
                    if mask.sum() >= 24:
                        score[band] = np.sqrt(
                            np.mean((est[mask] - truth[mask, j, None]) ** 2, axis=0)
                        )
    save("outage-amounts.json", dict(windows=TIMES, coefficients=counts))
    return result


def check():
    estimates = outages()
    ref = read(HERE / "renewal-scores.json")
    codes = read(HERE / "stress-scope.json")["channels"]
    for law in LAWS:
        method = law + "outside"
        summary = {}
        for code in codes:
            for n, (size, index) in enumerate(TIMES):
                data = {
                    c: {k: v.copy() for k, v in seq.items()} for c, seq in ref.items()
                }
                for c, sites in estimates.items():
                    for obs in sites.values():
                        if obs["channel"] != code:
                            continue
                        for band, rmse in obs["alternatives"][law].items():
                            r = data[c][band]
                            old = r[obs["site"]]
                            assert not old["withheld"]
                            r[obs["site"]] = {
                                **old,
                                method: {**old[method], "rmse": rmse[n]},
                            }
                bands = broad(data, method)["bands"]
                bad = {
                    k: v
                    for k, v in bands.items()
                    if v["losses"]
                    or v["new"] < v["control"]
                    or (
                        k.startswith(("whole-", "week2-"))
                        and max(v["mean"], v["median"]) > 1.0e-10
                    )
                }
                peak = max(
                    [(v["worst"][2], k, *v["worst"][:2]) for k, v in bands.items()]
                )
                full = bands["whole-all"]
                summary[f"{code}-{size}-{index}"] = dict(
                    issues=bad, worst=peak, mean=full["mean"], wins=full["new"]
                )
        save(law + "-outages.json", summary)
        for m in (25, 4):
            s = [v for k, v in summary.items() if int(k.split("-")[1]) == m]
            print(
                law,
                m,
                len(s),
                sum(bool(x["issues"]) for x in s),
                max(x["worst"] for x in s),
            )


if __name__ == "__main__":
    check()
