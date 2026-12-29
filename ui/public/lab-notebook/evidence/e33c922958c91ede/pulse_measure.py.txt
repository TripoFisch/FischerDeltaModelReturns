"""Score all native samples. Report ambiguous turns as sensitivity checks."""

import pandas as pd

from mouth_score import events, turns
from pulse_fit import ROOT, digest, g, json, mt, np


def runs(x, v):
    # Split on both zero crossings and missing reports. A short interior run
    # between two turns is a completed pulse. Never double-count its volume.
    # Exact zeros do not establish a new direction. Use the last known
    # side within uninterrupted readings, or the first side at the start.
    x = x.copy()
    for a in np.flatnonzero((x == 0) & v):
        if a > 0 and v[a - 1] and x[a - 1] != 0:
            x[a] = x[a - 1]
        else:
            b = a + 1
            while b < len(x) and v[b] and x[b] == 0:
                b += 1
            if b < len(x) and v[b]:
                x[a] = x[b]
    starts = np.r_[
        0,
        np.flatnonzero((v[1:] != v[:-1]) | (np.signbit(x[1:]) != np.signbit(x[:-1])))
        + 1,
        len(v),
    ]
    return [(i, j) for i, j in zip(starts[:-1], starts[1:]) if v[i]]


def confirm(x, v, length):
    y = np.full_like(x, np.nan)
    last = None
    for i, j in runs(x, v):
        if not i or not v[i - 1]:
            last = None
        if j - i >= length:
            last = x[i + np.argmax(abs(x[i:j]))]
        if last is not None:
            y[i:j] = last
    return y


def shortfalls(x, y, rms):
    ok = np.isfinite(y)
    pred, seg = turns(x, ok, 0.0)
    observed, _ = turns(y, ok, 0.0)
    sides = {}
    short = set()
    censored = set()
    volume = 0.0
    k = 0
    for i, j in runs(y, ok):
        bound = i == 0 or not ok[i - 1] or j == len(y) or not ok[j]
        peak = abs(y[i:j]).max()
        if not bound and j - i <= 2:
            short.update((i, j))
            volume += 900 * abs(y[i:j]).sum()
            k += 1
        if bound:
            censored.update((i, j))
        for t in (i, j):
            sides.setdefault(t, []).append((j - i, peak / max(1e-9, rms), int(bound)))
    a = {}
    for i in pred:
        a.setdefault((seg[i], x[i] < 0), []).append(i)
    missed = []
    for t in observed:
        window = a.get((seg[t], y[t] < 0), [])
        if any(abs(t - i) <= 6 for i in window):
            first = next(i for i in window if abs(t - i) <= 6)
            window.remove(first)
        else:
            (left, lp, lc), (right, rp, rc) = sides[t]
            missed.append(
                dict(
                    sample=t,
                    short=t in short,
                    truncated=t in censored,
                    left=left,
                    right=right,
                    left_peak=lp,
                    right_peak=rp,
                    left_cut=lc,
                    right_cut=rc,
                )
            )
    return dict(
        pulses=k,
        short_m3=volume,
        all_m3=900 * np.abs(y[ok]).sum(),
        borders=len(set(observed) & short),
    ), missed


def check():
    # Two short runs touch three turns. The middle turn must be counted once.
    y = np.array([4.0, 4.0, 4.0, -1.0, 1.0, 1.0, -4.0, -4.0, -4.0])
    w, z = shortfalls(np.ones_like(y), y, 4.0)
    assert (w["pulses"], w["borders"], w["short_m3"], len(z)) == (2, 3, 2700.0, 3)
    assert np.all(
        confirm(y, np.isfinite(y), 3) == np.r_[np.ones(6) * 4, -np.ones(3) * 4]
    )
    y[4] = np.nan
    assert shortfalls(np.ones_like(y), y, 4.0)[0]["pulses"] == 0


def evaluate():
    old = json.loads((mt.HERE / "others-seal.json").read_text())["records"]
    locked = json.loads((mt.HERE / "pulse-seal.json").read_text())
    database = dict(g.series(2026))
    failed = []
    timing = []
    scores = []
    pulse = []
    for name, info in locked.items():
        case, ch, test, _ = name.split("-")
        ch = int(ch)
        with np.load(g.OUT / (name + ".npz")) as f:
            t = f["time"]
            z = {k: f[k] for k in ["solver", "blend", "existing"]}
            assert all(digest(a) == old[name]["hash"][k] for k, a in z.items())
        with np.load(ROOT / (name + ".npz")) as f:
            result = dict(f.items())
        assert {k: digest(a) for k, a in result.items()} == info["hash"]
        z.update(result)
        obs = database[g.REGISTER[ch]][0]
        y = (
            np.array([obs.get(int(i + info["offset"]), [np.nan])[0] for i in t])
            * info["factor"]
        )
        ok = np.isfinite(y)
        if ok.mean() < 0.8:
            continue
        ref = info["rms"] or 0.0
        group = "prior" if ch in g.CONTROL else "seven"
        key = dict(case=case, ch=ch, cohort=group, test=test)
        h = (t - info["first"]) / 3600
        for band, (lo, hi) in mt.PERIODS.items():
            j = (h > lo) & (h <= hi)
            if not j.any() or ok[j].mean() < 0.8:
                continue
            m = j & ok
            err = {k: np.sqrt(np.mean((a[m] - y[m]) ** 2)) for k, a in z.items()}
            for k, v in err.items():
                scores.append(
                    dict(
                        **key,
                        method=k,
                        band=band,
                        value=v,
                        current=err["blend"],
                        raw=err["solver"],
                        previous=err["existing"],
                        change=100 * (v / max(1e-8, err["blend"]) - 1),
                        loss=100 * (v / max(1e-8, err["solver"]) - 1),
                    )
                )
        if test not in ("base", "withinprior"):
            continue
        for k, x in z.items():
            row = events(x, y, 0.0)
            timing.append(dict(**key, method=k, check="raw", **row))
            if test != "base" or k not in ("blend", "existing", "solver"):
                continue
            volumes, missed = shortfalls(x, y, ref)
            assert row["missed"] == len(missed)
            failed.extend([dict(**key, method=k, **v) for v in missed])
            reverse = lambda b: np.maximum(-b, 0.0)
            pulse.append(
                dict(
                    **key,
                    method=k,
                    **volumes,
                    scale=ref,
                    missed_m3=900 * np.where((y < 0) & (x >= 0), reverse(y), 0).sum(),
                    false_m3=900 * np.where((y > 0) & (x < 0), reverse(x), 0).sum(),
                )
            )
            if ref > 0:
                timing.append(
                    dict(**key, method=k, check="quiet", **events(x, y, 0.03 * ref))
                )
            for length in (2, 4):
                estimate = confirm(x, ok, length)
                truth = confirm(y, ok, length)
                valid = np.isfinite(estimate + truth)
                timing.append(
                    dict(
                        **key,
                        method=k,
                        check=f"lasting{length}",
                        **events(estimate, np.where(valid, truth, np.nan), 0.0),
                    )
                )
    for label, items in [("turns", timing), ("missed", failed), ("water", pulse)]:
        pd.DataFrame(items).to_csv(
            mt.HERE / f"pulse-{label}.csv", index=False, float_format="%.9g"
        )
    z = pd.DataFrame(scores)
    for label, d in z.groupby("cohort"):
        d.to_csv(mt.HERE / f"pulse-error-{label}.csv", index=False, float_format="%.8g")
    z["wins"] = z.change < -1e-8
    z["veto"] = z.change > 5
    z["bad"] = z.loss > 5
    summary = z.groupby(["cohort", "test", "band", "method"], as_index=False).agg(
        n=("value", "size"),
        value=("value", "mean"),
        raw=("raw", "mean"),
        current=("current", "mean"),
        previous=("previous", "mean"),
        wins=("wins", "sum"),
        harm=("veto", "sum"),
        loss=("bad", "sum"),
        peak=("change", "max"),
        median=("change", "median"),
    )
    summary.to_csv(mt.HERE / "pulse-summary.csv", index=False)
    print(len(z), len(timing), len(failed))


if __name__ == "__main__":
    check()
    evaluate()
