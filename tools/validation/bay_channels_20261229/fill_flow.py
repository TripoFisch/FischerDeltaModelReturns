"""Test whether channel filling adds information to a fitted tide.

The 72 h history is strictly through each cutoff. No new term is passed to
the hydraulic solver. Per-gauge flow is integrated at five-minute resolution.
"""

from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
from scipy.signal import lfilter
from unittest.mock import patch
from other_gauges import REGISTER, CONTROL, series, history, clock, mt
from response_fit import proposals
from meter_ec import digest
from mouth_score import events
from port_source import CASES, BAY

D = Path("displacement")
D.mkdir(exist_ok=True)


def smooth(x, hours):
    a = np.exp(-1 / (12 * hours))
    return lfilter([1 - a], [1.0, -a], x, zi=[a * x[0]])[0]


def make(c):
    db = dict(series(2026))
    where = json.loads((BAY / "others-locations.json").read_text())
    ref = json.loads((BAY / "others-seal.json").read_text())["records"]
    st, _ = history(c)
    w, _, g, i, last, _, t = st[:7]
    mid = t[1:] - 150
    ledger = {}
    for ch, site in REGISTER.items():
        raw = w.flow[1:, g.channel_ids.index(ch), :].astype(float)
        frac = where[str(ch)]["fraction"]
        q = raw @ np.array([1 - frac, frac])
        storage = raw[:, 0] - raw[:, 1]
        inputs = {
            "balance": storage[:, None],
            "drain": np.c_[
                storage - smooth(storage, 1), smooth(storage, 1) - smooth(storage, 6)
            ],
            "asymmetry": np.c_[storage, np.abs(q), storage * np.sign(q)],
        }
        values = db[site][0]
        for row in clock.scenarios()[:2]:
            k = c + "-" + str(ch) + "-" + row[0] + "-axis"
            baseline = ref[k]
            stop = int(baseline["stop"])
            when = stop + np.arange(-287, 1) * 900
            v = np.array([values.get(int(z), [np.nan])[0] for z in when])
            end = int(np.searchsorted(t, stop))
            assert t[end] == stop and end <= i

            def prior(x):
                return np.interp(when, mid[:end], x[:end])

            u = prior(q)
            ok = np.isfinite(v + u)
            coeffs = {}

            def propose(x, y, water, demand):
                np.testing.assert_allclose(v, y, equal_nan=True)
                np.testing.assert_allclose(u, x)
                base, info = proposals(x, y, water, demand)
                fields = {a: base[a] for a in ("solver", "blend")}
                for name, xs in inputs.items():
                    inc = np.zeros_like(water)
                    if (
                        ok.sum() >= 216
                        and min(z.sum() for z in np.split(ok, 3)) >= 48
                        and info["sparse"]
                    ):
                        # Remove effects already explained by discharge,
                        # its slope and a constant. Fit only the remainder.
                        A = np.c_[np.ones(len(u)), u, np.gradient(u)]
                        G = np.stack([prior(col) for col in xs.T], axis=1)
                        b = np.linalg.lstsq(A[ok], np.c_[v[ok], G[ok]], rcond=None)[0]
                        innovation = np.c_[v, G] - A @ b
                        X = innovation[ok, 1:]
                        y0 = innovation[ok, 0]
                        # Regularize weak signals in units of observed flow.
                        penalty = 0.01 * max(1e-9, np.var(u[ok])) * len(y0)
                        beta = np.linalg.solve(
                            X.T @ X + penalty * np.eye(X.shape[1]), X.T @ y0
                        )
                        beta = beta / max(1.0, np.linalg.norm(beta))
                        Z = np.c_[np.ones(len(water)), water, 3 * np.gradient(water)]
                        dz = (xs[i:] - Z @ b[:, 1:]) @ beta
                        dz -= dz.mean()
                        cap = 0.25 * np.std(v[ok])
                        inc = dz * min(1.0, cap / max(np.std(dz), 1e-12))
                        coeffs[name] = beta.tolist()
                    fields[name] = base["blend"] + inc
                ev = max(
                    abs((val - water).sum()) / max(1.0, abs(water).sum())
                    for val in fields.values()
                )
                assert ev < 1e-10
                return fields, dict(residual=float(ev))

            with patch.object(clock, "options", propose):
                target, fields, meta = clock.forecast(
                    row, mid, q, t, values, t[i], t[-1]
                )
            hashed = {key: digest(a) for key, a in fields.items()}
            for name in ("solver", "blend"):
                assert hashed[name] == baseline["hash"][name], k
            assert meta["stop"] == stop
            ledger[k] = dict(
                hashes=hashed,
                stop=stop,
                held=baseline["held"],
                n=int(ok.sum()),
                coefficients=coeffs,
                residual=meta["residual"],
            )
            np.savez_compressed(D / (k + ".npz"), target=target, **fields)
    (D / (c + ".json")).write_text(json.dumps(ledger, indent=2) + "\n")
    print(c, len(ledger), flush=True)


def score():
    db = dict(series(2026))
    scores = []
    evs = []
    seals = {}
    for c in CASES:
        seals.update(json.loads((D / (c + ".json")).read_text()))
    assert len(seals) == 132
    for tag, rec in seals.items():
        c, ch, fit, _ = tag.split("-")
        ch = int(ch)
        with np.load(D / (tag + ".npz")) as pack:
            t = pack["target"]
            f = {k: pack[k] for k in rec["hashes"]}
            assert rec["hashes"] == {k: digest(z) for k, z in f.items()}
        assert t[0] > rec["stop"] and (np.diff(t) == 900).all()
        source = db[REGISTER[ch]][0]
        for shift in (-1, 0, 1) if fit == "base" else (0,):
            y = np.array([source.get(int(z + 900 * shift), [np.nan])[0] for z in t])
            h = (t - t[0]) / 3600 + 0.25
            if np.isfinite(y).mean() < 0.8:
                continue
            for name, z in f.items():
                row = dict(
                    case=c,
                    ch=ch,
                    prior=ch in CONTROL,
                    fit=fit,
                    shift=shift,
                    method=name,
                )
                evs.append(dict(**row, **events(z, y, 0.0)))
            for key, (l, u) in mt.PERIODS.items():
                part = (h > l) & (h <= u)
                mask = part & np.isfinite(y)
                if mask.sum() < 0.8 * part.sum():
                    continue
                error = lambda x: float(
                    np.sqrt(np.mean((np.broadcast_to(x, y.shape)[mask] - y[mask]) ** 2))
                )
                for name, z in f.items():
                    scores.append(
                        dict(
                            case=c,
                            ch=ch,
                            prior=ch in CONTROL,
                            fit=fit,
                            shift=shift,
                            method=name,
                            window=key,
                            n=mask.sum(),
                            error=error(z),
                            blend=error(f["blend"]),
                            solver=error(f["solver"]),
                            held=error(rec["held"])
                            if rec["held"] is not None
                            else np.nan,
                        )
                    )
    a = pd.DataFrame(scores)
    b = pd.DataFrame(evs)
    a.to_csv("flow-window.csv", index=False, float_format="%.10g")
    b.to_csv("flow-reversals.csv", index=False)
    Path("flow-digests.json").write_text(json.dumps(seals, indent=2) + "\n")
    out = []
    for target in ["grant", "all", "four", "seven"]:
        choose = lambda x: (
            x
            if target == "all"
            else x[x.ch == 213]
            if target == "grant"
            else x[x.prior == (target == "four")]
        )
        for (fit, shift, k), s in choose(a).groupby(["fit", "shift", "method"]):
            r = choose(b)
            e = r[(r.method == k) & (r.fit == fit) & (r["shift"] == shift)]
            z = s[s.window == "whole"]
            wk = s[s.window.isin(["week1", "week2"])]
            out.append(
                dict(
                    group=target,
                    fit=fit,
                    offset=shift,
                    method=k,
                    n=len(z),
                    rmse=z.error.mean(),
                    last=s[s.window == "d14"].error.mean(),
                    wins=(z.error < z.blend - 1e-8).sum(),
                    beat_hold=(z.error < z.held).sum(),
                    held_n=z.held.count(),
                    week_damage=(wk.error > wk.blend * 1.05).sum(),
                    turns=e.actual.sum(),
                    missed=e.missed.sum(),
                    false=e.false.sum(),
                    wrong=e.wrong.sum(),
                    targets=e.targets.sum(),
                )
            )
    r = pd.DataFrame(out)
    r.to_csv("flow-summary.csv", index=False, float_format="%.10g")
    print(
        r[(r.fit == "base") & (r.offset == 0) & r.group.isin(["grant", "all"])]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    if sys.argv[1] == "score":
        score()
    else:
        for case in sys.argv[1:]:
            make(case)
