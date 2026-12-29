"""Issue-only estimates, followed by a separate verification pass. Times are UTC."""

from freeport import (
    P,
    J,
    cnrfc,
    source,
    get_input,
    center,
    observations,
    summarize,
    FROZEN,
    Path,
    np,
    json,
    csv,
    water,
)
from datetime import datetime, timezone
import hashlib
from collections import defaultdict


def candidates(issue, start, n):
    t, h, prior, meta, r, k, pub = get_input(issue, start, n)
    if pub > start and issue != "2026111912":
        raise ValueError("later modification")
    assert t[k] < t[J + n]
    sl = slice(J + 1, J + 1 + n)
    tm = t[sl]
    leads = h[sl]
    after = leads > h[k]
    age = np.maximum(0, leads - h[k])
    ref = center(r)[sl]
    mean = prior[-100:].mean()
    daily = prior[1:].reshape(7, 96).mean(axis=1)
    meta.update(
        last=h[k],
        modified=pub,
        start=int(start),
        mean25=mean,
        endpoint=float(r[k]),
        launch=float(prior[-1]),
    )
    fields = {"flat": ref, "last": np.full(n, prior[-1]), "level": np.full(n, mean)}

    # Smooth the new *increments* over 25 hours with a trailing box filter,
    # so no launch or supplied hour changes in response to an extended tail.
    def replace(key, inc):
        inc = np.where(after, inc, 0.0)
        carry = np.convolve(np.maximum(-r[k], inc), np.ones(100) / 100)[:n]
        z = ref + carry
        np.testing.assert_array_equal(z[~after], ref[~after])
        assert np.isfinite(z).all() and np.all(z >= 0)
        fields[key] = z

    for tau in (48, 96):
        replace("relax" + str(tau), (mean - r[k]) * (1 - np.exp(-age / tau)))
    trend = (daily[-1] - daily[-3]) / 48
    line = np.clip(mean + trend * age, daily.min(), daily.max())
    # A bounded change relative to the join, not a jump to the pre-event minimum.
    replace("priorSlope", line - np.clip(mean, daily.min(), daily.max()))
    prev = r[k - 191 : k - 95].mean()
    last = r[k - 95 : k + 1].mean()
    a, b = prev - mean, last - mean
    falling = a * b > 0 and abs(b) < abs(a)
    tau = np.clip(-24 / np.log(abs(b / a)), 24, 240) if falling else None
    meta.update(receding=bool(falling), tau=tau)
    replace("recession", (mean - r[k]) * (1 - np.exp(-age / tau)) if falling else 0.0)
    replace("ease", (last - prev) * (1 - np.exp(-age / 24)) if falling else 0.0)
    # Separate the direct products, their lead support and the extended tail.
    for site in ["FPOC1", "WLKC1"]:
        for kind in ["median", "trimmed"]:
            tag = site + kind
            try:
                tx, q, mod = source(issue, site, kind)
            except (StopIteration, FileNotFoundError, ValueError) as error:
                meta[tag] = str(error) or "no validated input"
                continue
            meta[tag] = dict(modified=int(mod), last=(tx[-1] - start) / 3600)
            if mod > start and issue != "2026111912":
                continue
            if site == "FPOC1":
                u = np.interp(tm, tx, q, left=np.nan, right=np.nan)
                fields["native" + kind] = u
                if tx[-1] > t[k]:
                    replace(
                        "lower" + kind, np.interp(tm, tx, q) - np.interp(t[k], tx, q)
                    )
            else:
                for lag in (24, 48, 72):
                    if tm[-1] - lag * 3600 > tx[-1] or t[k] - lag * 3600 < tx[0]:
                        continue
                    v = np.interp(tm - lag * 3600, tx, q) - np.interp(
                        t[k] - lag * 3600, tx, q
                    )
                    tag = "pulse" + str(lag) + kind
                    replace(tag, v)
                    w = np.exp(-age / 96)
                    replace(tag + "R", v * w + (mean - r[k]) * (1 - w))
    # A native single-product comparison before its own end only.
    tt, f, _ = source(issue)
    fields["nativeSingle"] = np.interp(tm, tt, f, left=np.nan, right=np.nan)
    meta["sha256"] = {
        k: hashlib.sha256(x.astype("<f8").tobytes()).hexdigest()
        for k, x in fields.items()
    }
    return tm, leads, fields, meta


def score(issue, start, n):
    tm, h, fields, meta = candidates(issue, start, n)
    rows = []
    t = start + np.arange(-J, n + 50) * 900
    obs, vr = observations(t)
    meta["target"] = vr
    e = meta["last"]
    for target, obs0 in [("raw", obs), ("center", center(obs))]:
        y = obs0[J + 1 : J + 1 + n]
        for band, lo, hi in [
            ("direct", 0, e),
            ("extension", e, h[-1]),
            ("first5", 0, 120),
            ("week1", 0, 168),
            ("week2", 168, h[-1]),
            ("final4", 240, h[-1]),
            ("day14", 312, h[-1]),
            ("all", 0, h[-1]),
        ]:
            for key, v in fields.items():
                mask = (h > lo) & (h <= hi)
                if key.startswith("native"):
                    mask &= np.isfinite(v)
                if not mask.any():
                    continue
                d = summarize(v, y, mask)
                if not d["n"]:
                    continue
                r = summarize(fields["flat"], y, mask)
                assert d["n"] == r["n"]
                rows.append(
                    dict(
                        issue=issue,
                        start=start,
                        target=target,
                        band=band,
                        method=key,
                        **d,
                        delta=d["rmse"] - r["rmse"],
                        step=float(v[h > e][0] - v[h <= e][-1])
                        if not key.startswith("native")
                        else None,
                    )
                )
    return rows, meta, fields


def run(issues, name, fresh=False):
    rows, allmeta = [], {}
    for issue in issues:
        start = cnrfc.issue_time(issue) + 86400 if fresh else FROZEN
        try:
            data, m, fields = score(issue, start, 1344 if fresh else 1328)
        except (ValueError, KeyError, FileNotFoundError) as err:
            allmeta[issue] = {"error": str(err)[:130]}
            continue
        allmeta[issue] = m
        rows += data
        if not fresh:
            h = np.arange(1, 1329) / 4
            if issue == "2026111912":
                assert np.max(abs(water(h) - fields["flat"])) < 0.00005
            np.savez_compressed(P / ("curves-" + issue + ".npz"), **fields)
    print(len(rows), len(allmeta))
    Path(name + "-inputs.json").write_text(
        json.dumps(allmeta, indent=2, allow_nan=False) + "\n"
    )
    if rows:
        with open(name + "-scores.csv", "w", newline="") as f:
            cw = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            cw.writeheader()
            cw.writerows(rows)
    return rows


if __name__ == "__main__":
    import sys

    if sys.argv[-1] == "dev":
        issues = json.loads(Path("freeport-wide.json").read_text())
        assert len(issues) == 20
        run(issues, "freeport-storm", True)
    else:
        run(
            ["2026111912", "2026111818", "2026111812", "2026111712"], "freeport-example"
        )
