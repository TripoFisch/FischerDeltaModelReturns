"""Can an upstream or downstream gauge be forecast without spreading a tidal phase into the next day?"""

from freeport import (
    source,
    cnrfc,
    delta,
    json,
    csv,
    Path,
    np,
    J,
    center,
    observations,
    summarize,
    ROOT,
)
from unittest.mock import patch
import freeport, time
from datetime import datetime
from email.utils import parsedate_to_datetime
import hashlib

PTS = {"FPOC1": "11447650", "VONC1": "11425500"}


def fit(h):
    angle = 2 * np.pi * np.outer(h, 1 / np.array([24, 25.81934, 12, 12.4206]))
    return np.c_[np.cos(angle), np.sin(angle)]


def estimate(early, hr, f, prev):
    # No future measurements accepted. hr=0 at the later verification start.
    last = len(early) - 1
    assert last in (J, 3 * J) and np.all(np.diff(hr) == 0.25) and hr[last] == 0
    assert np.isfinite(early[-1]) and np.isfinite(f[last])
    h = hr[last + 1 : -49]
    observed = early[-J - 1 :]
    ref = f[last - J : last + 1]
    n = len(h)
    valid = hr <= hr[np.where(np.isfinite(f))[0][-1]]
    e = hr[valid][-1]
    future = hr[last + 1 :]
    base = np.interp(future, hr[valid & np.isfinite(f)], f[valid & np.isfinite(f)])
    diff = np.nanmean((observed - ref)[-100:])
    times = hr[last - J : last + 1]
    design = np.c_[np.ones(len(times)), times / 168, fit(times)]
    ok = np.isfinite(observed)
    x = np.linalg.lstsq(design[ok], observed[ok], rcond=None)[0]

    def combine(bias, length=24):
        synth = np.maximum(0, base + bias * np.maximum(0, 1 - future / length))
        return center(np.r_[observed, synth])[J + 1 : -49]

    launch = observed[-1] - ref[-1]
    reference = combine(launch)
    out = dict(
        standard=reference,
        steady=np.full(n, observed[-1]),
        recent=np.full(n, observed[-100:].mean()),
        splice=combine(0),
        daily=combine(diff),
        twodays=combine(diff, 48),
        detrended=combine(x[0] - ref[-1]),
    )
    # Verify the operational join before any alternative is considered.
    archive = [float(a) if np.isfinite(a) else None for a in f[last - J :]]
    m, k = delta.extend(observed.tolist(), archive, J, len(archive), delta.BLEND)
    assert e == (k - J) / 4
    np.testing.assert_allclose(reference, center(np.array(m))[J + 1 : -49], atol=1e-9)
    # Reuse the declared endpoint rules at the other gauge.
    if e < h[-1]:
        endpoint = f[valid][-1]
        age = np.maximum(0, h - e)
        daily = observed[1:].reshape(7, 96).mean(1)
        level = out["recent"][0]

        def carry(tag, v):
            assert np.isfinite(v).all()
            increment = np.where(age > 0, np.maximum(-endpoint, v), 0.0)
            out[tag] = reference + np.convolve(increment, np.ones(100) / 100)[:n]

        for tau in (48, 96):
            carry("decay" + str(tau), (level - endpoint) * (1 - np.exp(-age / tau)))
        slope = (daily[-1] - daily[-3]) / 48
        carry(
            "clip",
            np.clip(level + slope * age, daily.min(), daily.max())
            - np.clip(level, daily.min(), daily.max()),
        )
        k = int(J + e * 4)
        a, b = np.mean(m[k - 191 : k - 95]) - level, np.mean(m[k - 95 : k + 1]) - level
        falls = a * b > 0 and abs(b) < abs(a)
        tau = np.clip(-24 / np.log(abs(b / a)), 24, 240) if falls else None
        carry("recede", (level - endpoint) * (1 - np.exp(-age / tau)) if falls else 0.0)
        carry("coast", (b - a) * (1 - np.exp(-age / 24)) if falls else 0.0)
    # Output comparison only. The external solver already contains a tide.
    for name, duration in [("seven", J), ("long", last)]:
        y = early[-duration - 1 :]
        osc = y - center(y)
        use = np.isfinite(osc)
        if use.sum() < 0.8 * (len(y) - 99):
            continue
        phi = fit(hr[last - duration : last + 1][use])
        amp = fit(h) @ np.linalg.lstsq(phi, osc[use], rcond=None)[0]
        for method, gain in [
            ("fixed", 1.0),
            ("fade", np.exp(-h / 168)),
            (
                "flow",
                np.clip(
                    np.sqrt(
                        np.maximum(0.01, observed[-100:].mean())
                        / np.maximum(0.01, reference)
                    ),
                    0.5,
                    2,
                ),
            ),
        ]:
            out[name + method] = reference + amp * gain
    if prev is not None:
        a, b = prev
        support = hr[last - J : last + 1]
        pred = np.interp(support, a, b, left=np.nan, right=np.nan)
        daily = (observed - pred)[-384:].reshape(4, 96)
        if np.all(np.isfinite(daily)):
            bias = daily.mean(axis=1)
            med = np.median(bias)
            for tag, tau in [("memory48", 48), ("memory120", 120), ("consistent", 120)]:
                adjustment = med * np.minimum(h / 24, 1) * np.exp(-h / tau)
                if tag == "consistent" and not np.all(med * bias > 0):
                    adjustment *= 0
                out[tag] = np.maximum(0, reference + adjustment)
    return e, out


def trial(issue, point):
    start = cnrfc.issue_time(issue) + 86400
    n = 336 * 4
    d = J if issue == "2026010812" else 3 * J
    ticks = start + np.arange(-d, n + 50) * 900
    assert ticks[0] >= cnrfc.issue_time("2026010100")
    t, q, pub = source(issue, point)
    if pub > start:
        raise ValueError("published late")
    clock = (ticks - start) / 3600
    f = np.interp(ticks, t, q, left=np.nan, right=np.nan)
    days = time.strftime("%Y%m%d%H", time.gmtime(start - 6 * 86400))
    prev = None
    try:
        past, k, p0 = source(days, point)
        if p0 <= start and past[-1] >= start:
            prev = ((past - start) / 3600, k)
    except (FileNotFoundError, ValueError):
        pass
    with patch.object(freeport, "SITE", PTS[point]):
        y, hist = observations(ticks[: d + 1])
        raw = y.copy()
        ok = np.flatnonzero(np.isfinite(y[-J - 1 :]))
        if len(ok) < 0.8 * (J + 1) or ok[0] != 0 or ok[-1] != J or max(np.diff(ok)) > 5:
            raise ValueError("incomplete seven days")
        y[-J - 1 :] = np.interp(np.arange(J + 1), ok, y[-J - 1 :][ok])
        e, fields = estimate(y, clock, f, prev)
        if d == 3 * J:
            _, check = estimate(y[-J - 1 :], clock[d - J :], f[d - J :], prev)
            for key, val in check.items():
                if not key.startswith("long"):
                    np.testing.assert_allclose(val, fields[key], atol=1e-9)
        hist.update(
            prior=days if prev is not None else None,
            end=e,
            source_modified=pub,
            launch=start,
            filled=int(J + 1 - len(ok)),
            history=d // 96,
            output={
                k: hashlib.sha256(v.astype("<f8").tobytes()).hexdigest()
                for k, v in fields.items()
            },
        )
        truth, verify = observations(ticks[d - 50 :])
    hist["verification"] = verify
    h = clock[d + 1 : -49]
    bands = dict(
        whole=(0, 336),
        w1=(0, 168),
        w2=(168, 336),
        first=(0, 48),
        next=(48, 120),
        middle=(120, 240),
        late=(240, 336),
        day14=(312, 336),
        native=(0, e),
        tail=(e, 336),
    )
    rows = []
    native = f[d + 1 : -49]
    for tag, values in [("raw", truth), ("center", center(truth))]:
        for lag in [-1, 0, 1]:
            obs = values[51 + lag : 51 + n + lag]
            if len(obs) != n:
                obs = np.r_[obs, np.nan]
            for name, (lo, hi) in bands.items():
                keep = (h > lo) & (h <= hi)
                good = keep & np.isfinite(obs)
                if not keep.any() or good.sum() < 0.8 * keep.sum():
                    continue
                group = dict(
                    site=point,
                    issue=issue,
                    target=tag,
                    minutes=int(lag * 15),
                    window=name,
                    n=int(good.sum()),
                    available=int(keep.sum()),
                )
                for k, z in dict(fields, native_product=native).items():
                    if not np.isfinite(z[good]).all():
                        continue
                    v = z[good] - obs[good]
                    rows.append(
                        dict(
                            **group,
                            method=k,
                            error=np.mean(v * v) ** 0.5,
                            bias=v.mean(),
                        )
                    )
    return rows, hist


def run():
    rows, meta = [], {}
    for point in PTS:
        for issue in json.loads(Path("freeport-wide.json").read_text()):
            key = point + "-" + issue
            try:
                a, m = trial(issue, point)
            except (ValueError, FileNotFoundError) as err:
                meta[key] = dict(missing=str(err)[:120])
                continue
            rows += a
            meta[key] = m
    with open("phase-scores.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    Path("phase-receipts.json").write_text(
        json.dumps(meta, indent=2, allow_nan=False) + "\n"
    )
    print(len(rows), [(k, v["missing"]) for k, v in meta.items() if "missing" in v])


if __name__ == "__main__":
    run()
