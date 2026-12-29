"""Historical day-account extrapolation. A hypothetical data clock, never a live issue."""

from pathlib import Path

import numpy as np

import account as a
from budget import series

AGES = (0, 2, 7)
CASES = ("hold", "damp", "tributaries", "hold_managed", "earlier")
BANDS = {"all": (0, 14), "first": (0, 3), "second": (7, 14)}
DATES = (1, 3, 7, 14)
LENGTH = 14
TAU = np.array([5, 5, 2, 2, 1, 1], float)


def available(days):
    # Use every fully supported period. Contiguous 2023–24 days remain contiguous.
    units = np.array([d.year for d in days])
    origins = np.array(
        [
            i
            for i in range(27, len(days) - 14)
            if days[i + 14] - days[i - 27] == 41 * a.DAY
        ]
    )
    assert all(days[i + 14] - days[i - 27] == 41 * a.DAY for i in origins)
    return units, origins


def lagged(terms, out, ages, tau, managed):
    source = terms[-1]
    slope = (source - terms[-4]) / 3.0
    changed = source + slope * np.cumsum(np.exp(-ages[:, None] / tau), axis=0)
    changed[:, :3] = np.maximum(changed[:, :3], 0.0)
    changed[:, 4] = np.minimum(changed[:, 4], 0.0)
    if managed:
        changed[:, 4:] = source[4:]
    return out[-1] + (changed - source).sum(axis=1)


def prior_windows(days, terms, out, age):
    # The latest eligible data are fixed before this function is called.
    # A day starts seven consecutive inputs. Its forecast must end before
    # the most recent seven input days without a break in the record.
    total = LENGTH + age
    z = np.array(
        [
            i
            for i in range(6, len(days) - 7 - total)
            if days[i + total] - days[i - 6] == (6 + total) * a.DAY
        ],
        int,
    )
    assert terms.shape == (len(days), 6) and len(days) == len(out)
    if len(z) < 5:
        return np.repeat(out[-1], LENGTH), np.full(5, -1, int)
    q = terms[-7:]
    scale = np.maximum(10.0, np.abs(q.mean(axis=0)))
    dist2 = np.zeros(len(z))
    for j in range(7):
        dist2 += np.sum(((terms[z - 6 + j] - q[j]) / scale) ** 2, axis=1)
    chosen = z[np.argsort(dist2, kind="stable")[:5]]
    assert np.all(chosen + total < len(days) - 7)
    leads = np.arange(age + 1, total + 1)
    return out[-1] + (out[chosen[:, None] + leads] - out[chosen, None]).mean(
        axis=0
    ), chosen


def calc(days, terms, out, age):
    lag = np.arange(1, LENGTH + age + 1)
    h0 = np.repeat(out[-1], LENGTH)
    damp = (out[-1] - out[-4]) / 3 * np.cumsum(np.exp(-lag / 3.0))
    a1 = lagged(terms, out, lag, TAU, False)
    a2 = lagged(terms, out, lag, TAU, True)
    nearest, choices = prior_windows(days, terms, out, age)
    pred = np.stack((h0, h0 + damp[age:], a1[age:], a2[age:], nearest))
    return pred, choices


def predict(days, terms, out, issues):
    chosen = np.empty((len(issues), len(AGES), 5), int)
    result = np.empty((len(issues), len(AGES), len(CASES), LENGTH))
    target = np.empty((len(issues), LENGTH))
    for i, d in enumerate(issues):
        for j, age in enumerate(AGES):
            cutoff = d - age + 1
            assert cutoff <= d + 1
            # Only prefix arrays pass into all candidates.
            result[i, j], chosen[i, j] = calc(
                days[:cutoff], terms[:cutoff], out[:cutoff], age
            )
        target[i] = out[d + 1 : d + 1 + LENGTH]
    assert np.isfinite(result).all() and np.isfinite(target).all()
    assert np.all(target > 0)
    delta = result - target[:, None, None]
    return delta, chosen, (np.sign(result) != np.sign(target[:, None, None]))


def audit(deltas, wrong, before, daily=False):
    mse = np.square(deltas)
    cmse = np.cumsum(mse, axis=-1)
    ref = np.square(before)
    summary = {}
    bands = {**BANDS, **{f"lead_{k}": (k - 1, k) for k in DATES}}
    if daily:
        bands.update({f"lead_{k}": (k - 1, k) for k in range(1, 15)})
        bands.update({f"through_{k}": (0, k) for k in range(1, 15)})
    for name, (l, r) in bands.items():
        e = deltas[:, l:r]
        values = mse[:, l:r].sum(axis=-1)
        base = ref[:, l:r].sum(axis=-1)
        summary[name] = {
            "n": int(e.size),
            "bias_m3s": float(e.mean()),
            "mae_m3s": float(abs(e).mean()),
            "rmse_m3s": float(np.sqrt(np.mean(np.square(e)))),
            "wrong_sign": int(wrong[:, l:r].sum()),
            "better_issues": int(np.sum(values < base)),
            "tied_issues": int(np.sum(values == base)),
        }
        if l == 0:
            assert np.allclose(cmse[:, r - 1], values)
    return summary


def report(delta, sign, choice):
    values = {
        "n": len(delta),
        "n_fallback": int((choice[:, 0] < 0).sum()),
        "scores": {},
    }
    for i, key in enumerate(CASES):
        values["scores"][key] = audit(delta[:, i], sign[:, i], delta[:, 0], True)
    trials = {}
    ctrl = values["scores"]["hold"]
    for name, s in values["scores"].items():
        mark = {
            "rmse_gain": s["all"]["rmse_m3s"] <= 0.99 * ctrl["all"]["rmse_m3s"],
            "mae_gain": s["all"]["mae_m3s"] < ctrl["all"]["mae_m3s"],
            "direction": s["all"]["wrong_sign"] <= ctrl["all"]["wrong_sign"],
            "first_safe": s["first"]["rmse_m3s"] <= 1.05 * ctrl["first"]["rmse_m3s"],
            "week2_safe": s["second"]["rmse_m3s"] <= 1.05 * ctrl["second"]["rmse_m3s"],
        }
        mark["passes"] = all(mark.values())
        trials[name] = mark
    values["criteria"] = trials
    return values


def summarize(year, origin, when, delta, chosen, sign):
    result = {}
    for status, idx in (("all", when), ("disjoint", when[::LENGTH])):
        sub = {}
        if status == "disjoint":
            assert np.all(np.diff(origin[idx]) >= LENGTH)
        for j, age in enumerate(AGES):
            metrics = report(delta[idx, j], sign[idx, j], chosen[idx, j])
            sub[age] = metrics
            if not age:
                print(
                    year,
                    status,
                    metrics["n"],
                    [
                        round(v["all"]["rmse_m3s"], 2)
                        for v in metrics["scores"].values()
                    ],
                )
        result[status] = sub
    return result


def main():
    for line in Path("supply.sha256").read_text().splitlines():
        h, f = line.split("  ", 1)
        assert a.sha(Path(f)) == h
    days, terms, out = series()
    units, origin = available(days)
    delta, chosen, sign = predict(days, terms, out, origin)
    indices = units[origin]
    output = {}
    for year in sorted(a.ALLOWED):
        mask = np.flatnonzero(indices == year)
        assert len(mask) >= 100
        output[year] = summarize(year, origin, mask, delta, chosen, sign)
    verdict = {
        key: all(
            y[status][age]["criteria"][key]["passes"]
            for y in output.values()
            for status in ("all", "disjoint")
            for age in (0, 2)
        )
        for key in CASES[1:]
    }
    p = Path("supply-errors.npz")
    np.savez_compressed(
        p,
        dates=np.asarray([d.isoformat() for d in days]),
        origin=origin,
        age=np.asarray(AGES),
        cases=np.asarray(CASES),
        delta=delta,
        earlier=chosen,
        wrong=sign,
    )
    a.store("supply", {"years": output, "sha256": a.sha(p), "research_passes": verdict})
    print("checks", verdict)


if __name__ == "__main__":
    main()
