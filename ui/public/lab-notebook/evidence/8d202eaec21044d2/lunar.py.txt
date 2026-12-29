"""A fixed 14-day fit and a single out-of-period test. No target-period driver."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

import windows
from observation import check, finish, get
from observed import DIRECTIONS, crossing, finite, match
from outlook import OMEGA, predict
from windows import clock_summary, pair, rms, usable

FRESH = ("2022-06", "2022-09")
COMPONENTS = {"N2": 28.439730, "Q1": 13.398661, "MN4": 57.423832, "MS4": 58.984104}
PRIMARY = "lunar"
REFERENCE = "previous"


def astronomical(t, x, target, extras, shrink):
    # Published constituent angular rates in degrees/hour. Fit only local data.
    omega = np.r_[OMEGA, [COMPONENTS[k] * np.pi / 10800 for k in extras]]

    def matrix(at):
        wt = (at[:, None] - t[0]) * omega
        return np.column_stack([np.ones(len(at)), np.cos(wt), np.sin(wt)])

    valid = finite(x)
    m = matrix(t[valid])
    y = x[valid]
    cond = np.linalg.cond(m)
    if shrink:
        # Fixed penalty one tenth the usual squared norm of a sinusoid.
        mod = np.arange(len(omega)) >= len(OMEGA)
        pen = np.r_[False, mod, mod]
        m = np.vstack([m, np.eye(m.shape[1])[pen] * np.sqrt(0.05 * len(m))])
        y = np.vstack([y, np.zeros((pen.sum(), 2))])
    co, _, rank, _ = np.linalg.lstsq(m, y, rcond=None)
    assert rank == m.shape[1]
    return matrix(target) @ co, cond


def memory(t, x, target, common):
    # Past-flow history enters the shear via odd saturating velocity terms.
    # At long leads the entire trailing hour consists of forecast mean speeds.
    u = x.mean(1)
    step = int(np.median(np.diff(t)))
    n = 60 // step + 1

    def features(clock, q, indices):
        design = []
        for i in indices:
            prev = q[i - n + 1 : i + 1]
            if len(prev) != n or not np.isfinite(prev).all():
                design.append([np.nan] * 5)
                continue
            age = clock[i] - clock[i - n + 1 : i + 1]
            weights = np.exp(-age / 30.0)
            weights /= weights.sum()
            a = (prev[-1] - prev[-2]) / age[-2]
            design.append(
                [
                    1.0,
                    prev[-1],
                    a,
                    np.tanh(weights @ prev / 0.35),
                    a * np.tanh(weights @ abs(prev) / 0.35),
                ]
            )
        return np.array(design)

    y = 0.5 * (x[:, 0] - x[:, 1])
    mat = features(t, u, np.arange(len(t)))
    good = finite(mat)
    beta = np.linalg.lstsq(mat[good], y[good], rcond=None)[0]
    # If the last observations were absent, use a steady first prediction
    # as history. Never fill with a test velocity.
    past = np.where(np.isfinite(u[-n:]), u[-n:], common[0])
    rhs = features(
        np.r_[t[-n:], target], np.r_[past, common], np.arange(n, n + len(target))
    )
    return pair(common, rhs @ beta)


def models(t, x, target):
    # No target velocity or second-fortnight support is accessible here.
    assert t[-1] < target[0]
    old, _u, rec, _ = predict(t, x, target)
    arms = {"common": old["common"], REFERENCE: old["independent"]}
    cond = {}
    for key, extras, shrink in [
        ("N2", ("N2",), False),
        (PRIMARY, ("N2", "Q1"), False),
        ("compound", tuple(COMPONENTS), False),
        ("regularized", tuple(COMPONENTS), True),
    ]:
        arms[key], cond[key] = astronomical(t, x, target, extras, shrink)
    v = arms[PRIMARY].mean(1)
    arms["lunar_common"] = pair(v, 0)
    arms["lunar_memory"] = memory(t, x, target, v)
    assert abs(arms["lunar_memory"].mean(1) - v).max() < 1e-12
    return arms, rec, old["last"], cond


def individual(t, obs, trial):
    # Count each individual layer reversal irrespective of the other layer.
    rows = {}
    for k, p in enumerate(("lower", "upper")):
        a = crossing(t, obs[:, k])
        b = crossing(t, trial[:, k])
        rows[p] = {}
        for way in DIRECTIONS:
            matches = match(t, a[way], [b[way]])
            observed = finite(obs)
            clean = []
            for x, y in matches:
                i, j = np.searchsorted(t, sorted((x, y)))
                if observed[max(0, i - 1) : j + 1].all():
                    clean.append(abs(y - x))
            rows[p][way] = {
                "observed": len(a[way]),
                "projected": len(b[way]),
                "paired": len(clean),
                "mae_min": np.mean(clean) if clean else None,
            }
    return rows


def run(q):
    t, x = q["fit"]
    target, observed = q["test"]
    arms, rec, last, cond = models(t, x, target)
    before = observed.copy()
    try:
        observed[:] = np.nan
        sentinel = models(t, x, target)[0]
    finally:
        observed[:] = before
    for key, y in arms.items():
        np.testing.assert_array_equal(y, sentinel[key])
    ok = finite(observed)
    for y in arms.values():
        assert finite(y).all()
        y[~ok] = np.nan
    # Score each prediction against the same reference. The astronomical
    # velocity mean varies with frequency set, so verify layer recombination
    # against each candidate's own mean, not the earlier five-frequency mean.
    outcome = {}
    for k, y in arms.items():
        one = score_distinct(t=target, obs=observed, base=arms[REFERENCE], trial=y)
        one["individual"] = individual(target, observed, y)
        one["daily"] = []
        for day in range(14):
            i = ok & ((target - target[0]) // 1440 == day)
            one["daily"].append(
                [int(i.sum()), rms(y[i] - observed[i]) if i.any() else None]
            )
        outcome[k] = one
    good = ok & finite(rec)
    simple = {"recurrence": rec, "last": last, **arms}
    side = (
        {k: rms(y[good] - observed[good]) for k, y in simple.items()}
        if good.any()
        else {}
    )
    return {
        "n": ok.sum(),
        "matched_repeat": good.sum(),
        "matched_repeat_rmse": side,
        "condition": cond,
        "target_mask_invariance": True,
        "arms": outcome,
    }


def score_distinct(t, obs, base, trial):
    from response import opposed

    ok = finite(obs)
    truth = opposed(obs)
    pred = opposed(trial)
    out = {
        "rmse_m_s": rms(trial[ok] - obs[ok]),
        "opposed_hits": (pred & truth).sum(),
        "opposed_misses": (~pred & truth).sum(),
        "opposed_false": (pred & ~truth).sum(),
        "maximum_mean_change_m_s": abs(trial[ok].mean(1) - base[ok].mean(1)).max(),
        "direction": {way: {} for way in DIRECTIONS},
    }
    for way, d in out["direction"].items():
        a = crossing(t, obs.mean(1))[way]
        reference = [crossing(t, y)[way] for y in obs.T]
        computed = [crossing(t, y)[way] for y in trial.T]
        previous = [crossing(t, y)[way] for y in base.T]

        def valid(pairs):
            good = []
            for p in pairs:
                i, j = np.searchsorted(t, [min(p), max(p)])
                if ok[max(i - 1, 0) : j + 1].all():
                    good.append(p)
            return good

        true = valid(match(t, a, reference))
        old = valid(match(t, a, reference + previous))
        pairs = valid(match(t, a, reference + computed))
        joint = valid(match(t, a, reference + computed + previous))
        d.update(
            measured=len(true),
            matched=len(pairs),
            baseline_matched=len(old),
            missed=len(true) - len(pairs),
            joint=len(joint),
            trial_mae_min=None,
            base_mae_min=None,
        )
        if joint:
            arr = np.array(joint)
            d.update(
                trial_mae_min=abs(arr[:, 1:3] - arr[:, 3:5]).mean(),
                base_mae_min=abs(arr[:, 1:3] - arr[:, 5:7]).mean(),
            )
        total = 0.0
        count = 0
        present = finite(obs)
        for row in pairs:
            i, j = np.searchsorted(t, [min(row), max(row)])
            if present[max(i - 1, 0) : j + 1].all():
                total += (abs(row[1] - row[3]) + abs(row[2] - row[4])) / 2
                count += 1
        assert count == d["matched"]
        d.update(
            penalized_mae_min=(total + 90 * d["missed"]) / d["measured"]
            if d["measured"]
            else None,
            all_matched_mae_min=total / count if count else None,
        )
    out["passes"] = bool(
        out["rmse_m_s"] < rms(base[ok] - obs[ok])
        and all(
            v["matched"] >= v["baseline_matched"]
            and v["joint"] >= 12
            and v["trial_mae_min"] < v["base_mae_min"]
            for v in out["direction"].values()
        )
    )
    return out


def fresh_campaigns():
    # Process-local override of month selection. No shared file edits.
    with (
        patch.object(windows, "WINDOWS", FRESH),
        patch.object(windows, "PROFILES", ("CM24", "CM31")),
    ):
        for k, q in windows.campaigns():
            if k.startswith(("CM24-", "CM31-")):
                yield k, q


def execute(fresh):
    rows = {}
    controls = get("outlook")["sites"]
    iterator = fresh_campaigns() if fresh else windows.campaigns()
    for k, q in iterator:
        r = clock_summary(q)
        if usable(q):
            r["score"] = run(q)
            if not fresh:
                reference = controls[k]["score"]["arms"]
                for arm, old in (("common", "common"), (REFERENCE, "independent")):
                    assert (
                        abs(
                            r["score"]["arms"][arm]["rmse_m_s"]
                            - reference[old]["rmse_m_s"]
                        )
                        < 1e-12
                    )
        rows[k] = r
    return rows


if __name__ == "__main__":
    check("lunar")
    assert not Path("lunar.json").exists()
    development = execute(False)
    assert sum(r["supported"] for r in development.values()) == 12
    reserved = execute(True)
    assert len(reserved) == 4
    finish("lunar", development=development, reserved=reserved)
