"""Compare only hash-verified station outputs with the same target times."""

import pandas as pd

from mouth_score import events
from response_fit import DIR as ROOT
from response_fit import EXTRA
from rotation import data, digest, json, mt, np
from sherman import HERE


def check():
    scores = []
    turns = []
    db = data()
    frozen = json.loads((HERE / "response-lock.json").read_text())
    for name, r in frozen.items():
        case, channel, test = name.split("-")
        ch = int(channel)
        with np.load(ROOT / f"{name}.npz") as f:
            t = f["time"]
            z = {k: f[k] for k in r["hash"]}
        assert {k: digest(v) for k, v in z.items()} == r["hash"]
        assert (
            np.all(np.diff(t) == 900)
            and t[0] == r["first"] + 900
            and t[-1] == r["last"]
        )
        y = (
            np.array([db[ch].get(int(tm + r["offset"]), [np.nan])[0] for tm in t])
            * r["factor"]
        )
        lead = (t - r["first"]) / 3600.0
        for band, (lo, hi) in mt.PERIODS.items():
            j = (lead > lo) & (lead <= hi)
            if not j.any() or np.isfinite(y[j]).mean() < 0.8:
                continue
            idx = j & np.isfinite(y)
            err = {k: np.mean((a[idx] - y[idx]) ** 2) ** 0.5 for k, a in z.items()}
            for key, a in z.items():
                ident = dict(case=case, ch=ch, test=test, method=key)
                scores.append(
                    dict(
                        **ident,
                        band=band,
                        n=int(idx.sum()),
                        raw=err["solver"],
                        earlier=err["existing"],
                        value=err[key],
                        literal=err["literal"],
                        shift=100 * (err[key] / err["literal"] - 1.0),
                        difference=err[key] - err["existing"],
                        delta=100 * (err[key] / err["solver"] - 1.0),
                        change=100 * (err[key] / err["existing"] - 1.0),
                        bias=np.mean(a[idx] - y[idx]),
                        minutes=r["phase_minutes"],
                        gain=r["gain"],
                    )
                )
                if band == "whole":
                    changes = (
                        np.flatnonzero(
                            np.diff(np.signbit(y)) & np.isfinite(y[1:] + y[:-1])
                        )
                        + 1
                    )
                    brief = 0
                    for u, v in zip(changes, changes[1:]):
                        if v - u <= 2 and np.isfinite(y[u : v + 1]).all():
                            brief += 1
                    turns.append(dict(**ident, brief=brief, **events(a, y, 0.0)))
    d = pd.DataFrame(scores)
    t = pd.DataFrame(turns)
    # Existing combined-gain evaluation in stress_flow applies its factor to
    # matching 'both' cases. Check the original controls at native precision.
    old = pd.read_csv(HERE / "current-stress-checks.csv")
    a = d[
        (d.method == "existing")
        & (d.band != "first")
        & ~d.test.isin(["early", "late", *EXTRA])
    ]
    b = old[old.method.isin(a.test.unique())].rename(
        columns={"method": "test", "c": "case"}
    )
    x = a.merge(
        b, on=["case", "ch", "test", "band"], suffixes=("_new", "_old"), validate="1:1"
    )
    assert len(x) == len(a) == len(b)
    np.testing.assert_allclose(x.raw_new, x.raw_old, atol=1e-7, rtol=1e-9)
    np.testing.assert_allclose(x.value, x.fit, atol=1e-7, rtol=1e-9)
    d["lostshift"] = d["shift"] > 5
    d["wonshift"] = d["shift"] < -1e-8
    d["wins"] = d.value < d.raw
    d["better"] = d.value < d.earlier - 1e-8
    d["loss"] = d.delta > 5
    d["more"] = d.change > 5
    d["same"] = np.abs(d.value - d.earlier) < 1e-8
    roll = d.groupby(["test", "band", "method"], as_index=False).agg(
        n=("value", "size"),
        value=("value", "mean"),
        raw=("raw", "mean"),
        lostshift=("lostshift", "sum"),
        wonshift=("wonshift", "sum"),
        peakshift=("shift", "max"),
        earlier=("earlier", "mean"),
        wins=("wins", "sum"),
        better=("better", "sum"),
        same=("same", "sum"),
        bad=("loss", "sum"),
        worse=("more", "sum"),
        max_raw=("delta", "max"),
        max_new=("change", "max"),
        median_raw=("delta", "median"),
        median_new=("change", "median"),
    )
    g = t.groupby(["test", "method"], as_index=False)[
        [
            "brief",
            "targets",
            "wrong",
            "missed_hours",
            "false_hours",
            "actual",
            "matched",
            "missed",
            "false",
            "minutes",
            "lag",
        ]
    ].sum()
    g["MAE"] = g.minutes / g.matched
    g["offset"] = g.lag / g.matched
    for k, v in [("skill", d), ("rollup", roll), ("events", t), ("timing", g)]:
        v.to_csv(HERE / f"response-{k}.csv", index=False, float_format="%.11g")
    print(
        "verified earlier rows",
        len(x),
        "whole station errors",
        len(t),
        "peak volume residual",
        max(r["volume"] for r in frozen.values()),
    )


if __name__ == "__main__":
    check()
