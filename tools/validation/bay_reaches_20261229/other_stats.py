"""Matched errors and event support, keeping the seven-site transfer separate."""

import pandas as pd

from mouth_score import events
from other_gauges import CONTROL, OUT, json, mt, np, series


def analyze():
    archive = dict(series(2026))
    data = json.loads((mt.HERE / "others-seal.json").read_text())["records"]
    scores = []
    turns = []
    support = []
    for tag, info in data.items():
        case, code, test, pos = tag.split("-")
        ch = int(code)
        record = archive[info["site"]][0]
        with np.load(OUT / f"{tag}.npz") as z:
            t = z["time"]
            estimates = {k: z[k] for k in info["hash"]}
        from meter_ec import digest

        assert {k: digest(v) for k, v in estimates.items()} == info["hash"]
        assert (
            t[-1] == info["last"]
            and t[0] == info["first"] + 900
            and np.all(np.diff(t) == 900)
        )
        observed = np.array(
            [record.get(int(u + info["offset"]), [np.nan, False]) for u in t]
        )
        target = observed[:, 0] * info["factor"]
        h = (t - info["first"]) / 3600
        common = dict(
            cohort="prior" if ch in CONTROL else "seven",
            case=case,
            ch=ch,
            test=test,
            position=pos,
        )
        support.append(
            dict(
                **common,
                complete=int(np.isfinite(target).sum()),
                expected=len(target),
                fraction=np.isfinite(target).mean(),
                unqualified=observed[:, 1].sum(),
                history=info["observed"],
                fit=info["valid"],
                accepted=info["sparse"],
                held=info["held"],
                nonlinear=info["demand"],
                phase=info["phase_minutes"],
                gain=info["gain"],
                volume=info["volume"],
            )
        )
        if np.isfinite(target).mean() < 0.8:
            continue
        for band, (lo, hi) in mt.PERIODS.items():
            j = (h > lo) & (h <= hi)
            if not j.any() or np.isfinite(target[j]).mean() < 0.8:
                continue
            m = j & np.isfinite(target)
            y = target[m]
            errors = {
                k: np.sqrt(np.mean((v[m] - y) ** 2)) for k, v in estimates.items()
            }
            hold = (
                np.sqrt(np.mean((info["held"] - y) ** 2))
                if info["held"] is not None
                else np.nan
            )
            for key, v in estimates.items():
                scores.append(
                    dict(
                        **common,
                        method=key,
                        band=band,
                        n=m.sum(),
                        value=errors[key],
                        raw=errors["solver"],
                        reference=errors["existing"],
                        hold=hold,
                        bias=np.mean(v[m] - y),
                        wrong=np.mean(np.signbit(v[m]) != np.signbit(y)),
                        corr=np.corrcoef(v[m], y)[0, 1]
                        if np.std(y) > 0 and np.std(v[m]) > 0
                        else np.nan,
                    )
                )
                if band == "whole":
                    turns.append(dict(**common, method=key, **events(v, target, 0.0)))
    d = pd.DataFrame(scores)
    t = pd.DataFrame(turns)
    u = pd.DataFrame(support)
    assert not d.duplicated(["case", "ch", "test", "position", "method", "band"]).any()
    d["delta"] = 100 * (d.value / np.maximum(d.raw, 1e-9) - 1)
    d["cost"] = 100 * (d.value / np.maximum(d.reference, 1e-9) - 1)
    d["won"] = d.delta < -1e-8
    d["better"] = d.cost < -1e-8
    d["lost"] = d.delta > 5
    d["veto"] = d.cost > 5
    d["vsheld"] = d.value < d.hold

    def summary(df, keys):
        return df.groupby(keys, as_index=False).agg(
            n=("value", "size"),
            value=("value", "mean"),
            raw=("raw", "mean"),
            reference=("reference", "mean"),
            hold=("hold", "mean"),
            pairs=("hold", "count"),
            vsheld=("vsheld", "sum"),
            won=("won", "sum"),
            better=("better", "sum"),
            lost=("lost", "sum"),
            veto=("veto", "sum"),
            peak=("delta", "max"),
            peakvs=("cost", "max"),
            median=("delta", "median"),
            medvs=("cost", "median"),
            wrong=("wrong", "mean"),
            bias=("bias", "mean"),
        )

    g = summary(d, ["cohort", "test", "position", "method", "band"])
    j = summary(
        d.query("test=='base' and band=='whole'"),
        ["cohort", "ch", "position", "method"],
    )
    b = t.groupby(["cohort", "ch", "test", "position", "method"], as_index=False)[
        [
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
    b["error"] = b.minutes / b.matched
    b["direction"] = b.wrong / b.targets
    for k, q in [
        ("support", u),
        ("sites", j),
        ("events", t),
        ("events-sites", b),
        ("rollup", g),
    ]:
        q.to_csv(mt.HERE / f"others-{k}.csv", index=False, float_format="%.9g")
    for ch, part in d.groupby("ch"):
        part.to_csv(
            mt.HERE / f"others-skill-{ch}.csv", index=False, float_format="%.9g"
        )
    print(len(d), len(t))


if __name__ == "__main__":
    analyze()
