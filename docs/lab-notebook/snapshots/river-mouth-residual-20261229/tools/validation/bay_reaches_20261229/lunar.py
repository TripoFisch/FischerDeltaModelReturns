"""Frozen, gauge-only comparisons. All calculations use only earlier water."""

from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import json, hashlib, sys
from meter_tides import (
    read,
    SITES,
    HERE,
    SCR,
    DAY,
    PERIODS,
    fit_ok,
    estimates,
    fit,
    center,
    basis,
    BASIC,
    DETAILED,
    starts,
    hydraulic,
)
from scipy.stats import median_abs_deviation

# Fixed rule. Partial correction is the primary test. Other choices are
# sensitivity calculations and are preserved even if they seem better.
LEVELS = [21, 28, 35, 42, 56]
COMPARE = ("steady", "mean", "clock21", "astro28", "solver")


def vector(v):
    return np.arange(1 - len(v), 1, dtype=float) / 4


def present(v, days):
    a = v[-DAY * days :]
    return len(a) == days * DAY and fit_ok(a)


def harmonic(v, days, h, periods=DETAILED, robust=False):
    if not present(v, days):
        return None
    y = v[-days * DAY :]
    hp = vector(y)
    b = fit(y, hp, periods)
    if b is None:
        return None
    if robust:
        d = y - center(y)
        mask = np.isfinite(d)
        x = basis(hp[mask], periods)
        d = d[mask]
        for _ in range(6):
            e = d - x @ b
            scale = median_abs_deviation(e, scale="normal")
            if scale < 1.0e-10:
                break
            weights = np.sqrt(
                np.minimum(1.0, 1.345 * scale / np.maximum(abs(e), 1e-10))
            )
            b = np.linalg.lstsq(x * weights[:, None], d * weights, rcond=None)[0]
    return basis(h, periods) @ b


def sensitivity(v, h):
    if not present(v, 56):
        return {}
    q = v[-56 * DAY :]
    t = vector(q)
    # Absolute index and reference are at the data cutoff, never the issue plus lead.
    bar = pd.Series(q).rolling(100, min_periods=90).mean().to_numpy()
    m = np.isfinite(q + bar)
    if m.sum() < 4000:
        return {}
    y = q - center(q)
    # The centered training anomaly is undefined at both edges. Retain
    # the last trailing mean independently for the issue-time sensitivity.
    m &= np.isfinite(y)
    if not np.isfinite(bar[-1]):
        return {}
    ref = np.nanmedian(bar[-28 * DAY :])
    spread = max(np.nanstd(bar), 1.0e-9)
    soft = np.clip((bar - ref) / spread, -2.0, 2.0)
    core = basis(t[m], DETAILED)
    # Unit information penalty relative to a comparable standardized mode.
    mod = soft[m, None] * basis(t[m], BASIC)
    a = np.column_stack((core, mod))
    scale = np.r_[np.zeros(core.shape[1]), np.full(mod.shape[1], m.sum() * 0.5)]
    b = np.linalg.solve(a.T @ a + np.diag(scale), a.T @ y[m])
    base = basis(h, DETAILED) @ b[: core.shape[1]]
    extra = soft[-1] * (basis(h, BASIC) @ b[core.shape[1] :])
    return dict(
        noresponse=base, channel=base + extra, relax=base + np.exp(-h / 168.0) * extra
    )


def assemble(past, h):
    # h is measured from the last permitted reading, including any embargo.
    x, _ = estimates(past, h)
    out = {s: x[s] for s in COMPARE if s in x}
    base = x["clock21"]
    mean = x["mean"]
    add = x.get("astro28", base) - base
    for name, gain in [("quarter", 0.25), ("half", 0.5), ("three", 0.75)]:
        out[name] = base + gain * add
    older = past[: -14 * DAY]
    interval = np.arange(1, 14 * DAY + 1) / 4
    c1 = harmonic(older, 21, interval, BASIC)
    c2 = harmonic(older, 28, interval)
    z = past[-14 * DAY :]
    if c1 is not None and c2 is not None and fit_ok(z) and "astro28" in x:
        u = z - center(z)
        select = np.isfinite(u)
        e = u[select] - c1[select]
        step = (c2 - c1)[select]
        a = e @ e
        b = (e - step) @ (e - step)
        winner = float(a > b)
        weight = a / max(a + b, 1.0e-12)
        gain = np.clip(e @ step / max(1.0e-12, step @ step), 0.0, 1.0)
        out["winner"] = base + winner * add
        out["inverse"] = base + weight * add
        out["prior"] = base + gain * add
    windows = [harmonic(past, days, h) for days in LEVELS]
    if all(v is not None for v in windows):
        # A detailed 21-day solution here uses the same astronomical basis
        # as the other windows. The independent clock21 uses four constituents.
        stack = np.stack(windows)
        out["average"] = mean + stack.mean(axis=0)
        out["median"] = mean + np.median(stack, axis=0)
        out["recent"] = mean + np.average(stack, axis=0, weights=[2, 2, 1, 1, 1])
    hub = harmonic(past, 28, h, robust=True)
    if hub is not None:
        out["robust"] = mean + hub
    out.update({k: mean + v for k, v in sensitivity(past, h).items()})
    return out


def clocks(year):
    if year in (2024, 2026):
        return list(starts(year))
    assert year in (2022, 2023)
    return [
        (
            f"month{m}",
            int(datetime(year, m, 1, 8, tzinfo=timezone.utc).timestamp()),
            336,
        )
        for m in (3, 5, 7, 9)
    ]


def one(year, site, data, label, now, hours, embargo, rows, diagnostics):
    t = now + np.arange(1, 4 * hours + 1) * 900
    start = now - 3600 * embargo
    tp = start + np.arange(1 - 60 * DAY, 1) * 900
    assert tp.max() <= now and tp.max() < t.min()
    v = np.array([data.get(int(i), [np.nan])[0] for i in tp])
    item = dict(
        site=site,
        issue=label,
        embargo=embargo,
        start=now,
        last=int(tp.max()),
        n=int(np.isfinite(v).sum()),
    )
    diagnostics.append(item)
    try:
        p = assemble(v, (t - start) / 3600)
    except ValueError as err:
        if str(err) not in ("history", "inadequate complete windows"):
            raise
        item["skip"] = str(err)
        return
    if year == 2026 and not embargo:
        q = dict(p)
        hydraulic(site, label, t, q, data)
        if "solver" in q:
            p["solver"] = q["solver"]
    tags = list(p)
    item["methods"] = tags
    x = np.column_stack(list(p.values()))
    assert np.isfinite(x).all()
    item["artifact"] = hashlib.sha256(x.astype("<f8").tobytes()).hexdigest()
    archive = SCR / "lunar"
    archive.mkdir(exist_ok=True)
    for key, offset, scale in [
        ("stable", 0, 1),
        ("early", -900, 1),
        ("late", 900, 1),
        ("high", 0, 1.03),
        ("low", 0, 0.97),
        ("clean", 0, 1),
    ]:
        if embargo and key != "stable":
            continue
        pairs = [data.get(int(j) + offset, (np.nan, False)) for j in t]
        y = np.array([z[0] for z in pairs]) * scale
        if key == "clean":
            y[~np.array([z[1] for z in pairs], bool)] = np.nan
        if np.isfinite(y).mean() < 0.8:
            continue
        if key == "stable":
            np.savez_compressed(
                archive / f"{year}-{site}-{label}-{embargo}.npz",
                obs=y,
                forecast=x,
                methods=tags,
                time=t,
                issue=now,
                level=v[-100:],
            )
        for band, (lo, hi) in PERIODS.items():
            z = (t > now + 3600 * lo) & (t <= now + 3600 * hi)
            valid = z & np.isfinite(y)
            if valid.sum() < 0.80 * z.sum():
                continue
            e = x[valid] - y[valid, None]
            err = np.sqrt(np.mean(e * e, axis=0))
            bias = e.mean(axis=0)
            sign = (x[valid] * y[valid, None] > 0.0).mean(axis=0)
            meta = dict(
                site=site,
                issue=label,
                embargo=embargo,
                check=key,
                band=band,
                n=int(valid.sum()),
            )
            for i, k in enumerate(tags):
                rows.append(
                    dict(**meta, method=k, rmse=err[i], bias=bias[i], direction=sign[i])
                )


def test(year):
    files = json.loads((HERE / f"discharge-archive-{year}.json").read_text())
    assert set(files) == set(SITES)
    diagnostics = []
    rows = []
    logs = {}
    for site, a in files.items():
        data, note = read([x for x in a["sources"] if "sha256" in x])
        logs[site] = note
        for label, t, h in clocks(year):
            for embargo in [0, 24]:
                one(year, site, data, label, t, h, embargo, rows, diagnostics)
    df = pd.DataFrame(rows)
    df.to_csv(HERE / f"lunar-{year}.csv", index=False)
    (HERE / f"lunar-{year}.json").write_text(
        json.dumps(dict(inputs=logs, cases=diagnostics), indent=2) + "\n"
    )
    if year in (2024, 2026):
        old = pd.read_csv(HERE / f"meter-score-{year}.csv", dtype=dict(site=str))
        base = df.query("embargo==0 and check=='stable'")
        both = base.merge(
            old.query("challenge=='stable'"),
            left_on=["site", "issue", "band", "method"],
            right_on=["site", "date", "period", "method"],
        )
        assert len(both) > 100
        np.testing.assert_allclose(both.rmse_x, both.rmse_y, atol=1e-8, rtol=1e-10)
        print("overlap", len(both))
    compare(df, year)


def compare(df, year):
    rows = []
    for (embargo, check, band), part in df.groupby(["embargo", "check", "band"]):
        z = part.pivot(index=["site", "issue"], columns="method", values="rmse")
        for ref in COMPARE:
            if ref not in z:
                continue
            for key in z.columns:
                if ref == key:
                    continue
                good = z[[ref, key]].dropna()
                if good.empty:
                    continue
                percent = (good[key] / good[ref] - 1) * 100
                rows.append(
                    dict(
                        embargo=embargo,
                        check=check,
                        band=band,
                        control=ref,
                        method=key,
                        n=len(good),
                        before=good[ref].mean(),
                        after=good[key].mean(),
                        wins=int((percent < -1e-7).sum()),
                        bad=int((percent > 5).sum()),
                        high=percent.max(),
                        worst=".".join(percent.idxmax()),
                        mean=percent.mean(),
                        median=percent.median(),
                    )
                )
    table = pd.DataFrame(rows)
    table.to_csv(HERE / f"lunar-{year}-pair.csv", index=False)
    print(
        table.query(
            "control=='clock21' and check=='stable' and band=='whole' and embargo==0"
        )[["method", "n", "after", "wins", "bad", "mean", "high"]]
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    test(int(sys.argv[1]))
