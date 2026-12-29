"""Tidal current estimates with sparse and potentially mistimed antecedents."""

from current import np, json, mt, data, CASES, HERE, SCR, TR, csv_rows
from stress_flow import coeff, predict
from meter_ec import digest
from collections import defaultdict


def sparse(q, z, k):
    ok = np.isfinite(z)
    weights = np.ones(100)
    n = np.convolve(ok.astype(float), weights, "valid")
    keep = ok[50:-49] & (n >= 4 * k)

    def center(x):
        m = np.convolve(np.where(ok, x, 0.0), weights, "valid") / np.maximum(1, n)
        return x[50:-49] - m

    a = center(q)
    d = np.gradient(a) * 4 / (2 * np.pi / 12.4206012)
    y = center(z)
    if keep.sum() < 24:
        return None
    return solve(np.c_[a, d][keep], y[keep])


def solve(X, y):
    if len(y) < 24 or np.linalg.cond(X) > 50:
        return None
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b if b[0] > 0 else None


def harmonic(q, z):
    t = np.arange(len(q)) / 4
    daily = 2 * np.pi * t / 24
    lunar = 2 * np.pi * t / 12.4206012
    design = np.c_[
        np.ones(len(t)), np.cos(daily), np.sin(daily), np.cos(lunar), np.sin(lunar)
    ]
    good = np.isfinite(z)
    if good.sum() < 96 or np.linalg.cond(design[good]) > 50:
        return None
    fit = np.linalg.lstsq(design[good], np.c_[q, z][good], rcond=None)[0]
    u, v = (design[:, 1:] @ fit[1:]).T
    return solve(np.c_[u, np.gradient(u) * 4 / (2 * np.pi / 12.4206012)], v)


def replay(c, j, ch, db, tab):
    with np.load(SCR / (c + "-admittance.npz")) as p:
        clock = p["t"]
        q = p["raw"][1:, j]
        i = int(p["i"])
    issue = clock[i]
    middle = clock[1:] - 150
    t = clock[i + 3 :: 3]
    h = (t - issue) / 3600
    z = lambda ts: np.array([db[ch].get(int(k), [np.nan])[0] for k in ts])
    y = z(t)
    raw = np.interp(t, middle[i:], q[i:])
    for name, shift in [
        ("intact", 0),
        ("out3", 0),
        ("half", 0),
        ("day", 0),
        ("early", -1),
        ("late", 1),
    ]:

        def sample(turn):
            cut = issue - max(0, turn) * 900
            hours = cut + np.arange(-287, 1) * 900
            stamp = hours + turn * 900
            assert stamp.max() <= issue
            check = z(stamp)
            m = np.arange(len(check))
            if name == "out3":
                check[(m // 12) % 4 == 3] = np.nan
            if name == "half":
                check[(m // 12) % 2 == 1] = np.nan
            if name == "day":
                check[96:192] = np.nan
            k = i - max(0, turn) * 3
            return np.interp(hours, middle[:k], q[:k]), check

        v, pre = sample(shift)
        b = coeff(v, pre)
        arms = dict(
            strict=b,
            mask12=sparse(v, pre, 12),
            mask18=sparse(v, pre, 18),
            harmonic=harmonic(v, pre),
        )
        if name in ("intact", "early", "late"):
            q3 = [coeff(*sample(shift + r)) for r in (-1, 0, 1)]
            if all(w is not None for w in q3):
                a = np.mean(q3, axis=0)
                variance = np.var(q3, axis=0)[1]
                beta = a.copy()
                beta[1] *= beta[1] ** 2 / max(1e-12, variance + beta[1] ** 2)
                arms.update(average=a, uncertain=beta)
            else:
                arms.update(average=None, uncertain=None)
        for arm, value in arms.items():
            pred = predict(q[i:], value)
            assert abs(np.sum(pred - q[i:])) * 300 < 1e-4
            if name == "intact" and arm == "strict":
                with np.load(SCR / f"{c}-current{ch}.npz") as p:
                    np.testing.assert_allclose(
                        pred, p["shortphase"], rtol=1e-10, atol=1e-7
                    )
            candidate = np.interp(t, middle[i:], pred)

            def rms(e):
                return (e[m] @ e[m] / sum(m)) ** 0.5

            for band, lo, hi in [
                ("whole", 0, 336),
                ("week1", 0, 168),
                ("week2", 168, 336),
                ("day14", 312, 336),
            ]:
                eligible = (h > lo) & (h <= hi)
                m = np.isfinite(y) & eligible
                if m.sum() < 0.8 * eligible.sum():
                    continue
                tab.append(
                    dict(
                        case=c,
                        site=mt.CHANNEL[ch],
                        test=name,
                        arm=arm,
                        band=band,
                        n=int(m.sum()),
                        usable=int(np.isfinite(pre).sum()),
                        fallback=int(value is None),
                        gain=value[0] if value is not None else None,
                        phase=value[1] if value is not None else None,
                        before=rms(raw - y),
                        after=rms(candidate - y),
                        hash=digest(pred),
                    )
                )


def summary(rows, key):
    cases = defaultdict(list)
    for r in rows:
        cases[(r["test"], r["arm"], r["band"])].append(r)
    table = []
    for (name, arm, band), u in cases.items():
        old, new = np.array([(r["before"], r["after"]) for r in u]).T
        rel = 100 * (new / old - 1)
        table.append(
            dict(
                test=name,
                arm=arm,
                band=band,
                n=len(u),
                fallback=sum(v["fallback"] for v in u),
                before=old.mean(),
                after=new.mean(),
                wins=int((rel < 0).sum()),
                median=np.median(rel),
                worst=rel.max(),
                loss5=int((rel > 5).sum()),
            )
        )
    csv_rows(key, table)
    csv_rows(key + "-cases", rows)


if __name__ == "__main__":
    db = data()
    rows = []
    for c in CASES:
        for j, ch in enumerate(mt.CHANNEL):
            replay(c, j, ch, db, rows)
    summary(rows, "meter-recovery")
