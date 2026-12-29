"""Pre-declared perturbations, true prelaunch gaps and separate clock stresses.

No extrapolation across a gap. Fixed solver run as prior. Clock stress does
not authorize reading later measurements before issue.
"""

from current import (
    CASES,
    SCR,
    TR,
    center,
    csv_rows,
    data,
    history,
    json,
    mean,
    mt,
    np,
    pivot,
)


def coeff(q, z):
    assert len(z) == len(q) == 288
    dq = q - center(q)
    d = np.gradient(dq) * 4 / (2 * np.pi / 12.4206012)
    y = z - center(z)
    m = np.isfinite(dq + d + y)
    if m.sum() < 24:
        # The strict window fit must flag the gap. No pseudo-data.
        return None
    b = np.linalg.lstsq(np.c_[dq, d][m], y[m], rcond=None)[0]
    return b if b[0] > 0 else None


def predict(x, b):
    if b is None:
        return x.copy()
    d = x - mean(x)
    return x + pivot(
        (b[0] - 1) * d + b[1] * np.gradient(d) * 12 / (2 * np.pi / 12.4206012)
    )


def score(r, c, ch, key, t, y, q, x, held, fit, status):
    for band, mask in (
        ("whole", t > 0),
        ("week1", t <= 168),
        ("week2", t > 168),
        ("d14", t > 312),
    ):
        if not mask.any():
            continue
        ok = mask & np.isfinite(y)
        if ok.sum() < 0.8 * mask.sum():
            continue
        err = lambda b: float(np.mean((b[ok] - y[ok]) ** 2) ** 0.5)
        a = err(q)
        v = err(x)
        r.append(
            dict(
                c=c,
                ch=ch,
                site=mt.CHANNEL[ch],
                method=key,
                band=band,
                status=status,
                count=int(ok.sum()),
                raw=a,
                fit=v,
                delta=100 * (v / a - 1),
                hold=err(np.full(len(x), held)) if np.isfinite(held) else None,
                agreement=100 * (x[ok] * y[ok] > 0).mean(),
                original=100 * (q[ok] * y[ok] > 0).mean(),
                gain=None if fit is None else fit[0],
                phase=None if fit is None else fit[1],
            )
        )


def windows(c, db, r):
    st, _ = history(c)
    w, _, g, i, end, _, clock = st[:7]
    issue = clock[i]
    regs = json.loads((TR / "public-flow.json").read_text())
    all_intervals = [(s, s + 3600 * h) for date, s, h in mt.starts(2026)]
    for ch, site in mt.CHANNEL.items():
        col = g.channel_ids.index(ch)
        fraction = regs[str(ch)]["fraction"]
        q = w.flow[1:, col].astype(float) @ np.array([1 - fraction, fraction])
        mid = clock[1:] - 150
        _historyq = q[:i]
        archive = db[ch]
        raw = lambda t: np.array([archive.get(int(k), [np.nan])[0] for k in t])
        for name, lag, training, verification, scale, gaps in [
            ("base", 0, 0, 0, 1, False),
            *(("delay" + str(x), x, 0, 0, 1, False) for x in [1, 6, 12, 24]),
            ("gaps", 0, 0, 0, 1, True),
            ("trainingearly", 0, -1, 0, 1, False),
            ("traininglate", 0, 1, 0, 1, False),
            ("bothearly", 0, -1, -1, 1, False),
            ("bothlate", 0, 1, 1, 1, False),
            ("toohigh", 0, 0, 0, 1.03, False),
            ("toolow", 0, 0, 0, 0.97, False),
            ("bothhigh", 0, 0, 0, 1.03, False),
            ("bothlow", 0, 0, 0, 0.97, False),
            ("withinprior", 0, 0, 0, 1, False),
        ]:
            early = name == "withinprior"
            stop = (
                issue - (3600 * lag + 900 * max(training, 0))
                if not early
                else issue - 4 * 86400
            )
            done = int(np.searchsorted(clock, stop))
            assert clock[done] == stop and done >= 288 * 3
            p = np.arange(stop - 72 * 3600 + 900, stop + 1, 900)
            mtimes = p + 900 * training
            assert mtimes.max() <= issue - 3600 * lag
            pre = raw(mtimes) * scale
            if gaps:
                pre[(np.arange(288) // 12) % 4 == 3] = np.nan
            pred = np.interp(p, mid[:done], q[:done])
            b = coeff(pred, pre)
            status = "strict_fit"
            if b is None:
                status = "fallback"
            if early:
                ix = (clock[1:] > issue - 72 * 3600) & (clock[1:] <= issue)
                iv = clock[1:][ix]
                if any(x < iv[-1] and y >= iv[0] for x, y in all_intervals):
                    continue
                assert p[-1] + 86400 < iv[0]
                t0 = issue - 72 * 3600
            else:
                ix = clock[1:] > issue
                iv = clock[1:][ix]
                t0 = issue
            t = iv[2::3]
            xt = q[ix]
            forecast = predict(xt, b)
            if name == "base":
                with np.load(SCR / f"{c}-current{ch}.npz") as f:
                    np.testing.assert_allclose(
                        f["shortphase"], forecast, rtol=1e-10, atol=1e-7
                    )
            assert abs((forecast - xt).sum()) * 300 < 1.0e-4
            result = lambda v: np.interp(t, mid[ix], v)
            h = (t - t0) / 3600
            y = raw(t + verification * 900) * (scale if name.startswith("both") else 1)
            held = pre[np.isfinite(pre)][-1] if np.isfinite(pre).any() else np.nan
            score(r, c, ch, name, h, y, result(xt), result(forecast), held, b, status)


def conclude(tag, r):
    csv_rows(tag + "-checks", r)
    summary = []
    for method, band in dict.fromkeys((x["method"], x["band"]) for x in r):
        x = [v for v in r if (v["method"], v["band"]) == (method, band)]
        a = lambda k: np.array([v[k] for v in x], float)
        d = dict(
            method=method,
            band=band,
            n=len(x),
            fallback=sum(k["status"] == "fallback" for k in x),
            raw=a("raw").mean(),
            fit=a("fit").mean(),
            median_pct=np.median(a("delta")),
            wins=(a("delta") < 0).sum(),
            losses=(a("delta") > 5).sum(),
            maxloss=a("delta").max(),
            hold_wins=(a("fit") < a("hold")).sum(),
            held=np.isfinite(a("hold")).sum(),
            dir_before=a("original").mean(),
            dir_after=a("agreement").mean(),
        )
        summary.append(d)
        if band == "whole":
            print(
                method,
                len(x),
                d["fallback"],
                *[
                    round(d[k], 2)
                    for k in ("raw", "fit", "wins", "losses", "hold_wins", "dir_after")
                ],
                flush=True,
            )
    csv_rows(tag + "-summary", summary)


if __name__ == "__main__":
    db = data()
    rows = []
    for c in CASES:
        windows(c, db, rows)
    conclude("current-stress", rows)
