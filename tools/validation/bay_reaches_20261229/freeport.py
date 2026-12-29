"""Rebuild only the Sacramento inflow. Keep issued values and later readings apart."""

from issued_flow import P, Path, hefs, cnrfc
from fdmr_plugins.dsm2.fields import tidefile_start, interval_s
from fdmr_runner import delta
import numpy as np
import h5py, sqlite3, json, os, hashlib, csv as csv
from email.utils import parsedate_to_datetime

ROOT = Path(os.environ["POOL"]) / "nov19-frozen"
FROZEN = cnrfc.issue_time("2026111912")
SITE = "11447650"
STEP = 900
J = 7 * 96


def water(h):
    with h5py.File(ROOT / "20261119T1200Z-asof/output/hist_fc_mss.h5", "r") as f:
        t = f["hydro/data/channel flow"]
        dt = interval_s(t.attrs["interval"][0])
        assert dt == 300
        origin = tidefile_start(t.attrs["start_time"][0])
        names = [s["name"].decode().strip() for s in f["hydro/geometry/qext"][:]]
        assert names.count("sac") == 1
        a = (
            f["hydro/data/inst qext flow"][:, names.index("sac")].astype("f8")
            * 0.3048**3
        )
        idx = (FROZEN + (h * 3600).astype(int) - origin) // dt
        np.testing.assert_array_equal(origin + idx * dt, FROZEN + h * 3600)
        return a[idx.astype(int)]


def observations(t):
    with sqlite3.connect(
        (ROOT / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
    ) as db:
        vals = db.execute(
            """SELECT t,value,qualifier,unit,fetched_at FROM obs JOIN series ON series.id=series_id
        WHERE source='usgs' AND site=? AND parameter='discharge' AND t BETWEEN ? AND ?
        AND value IS NOT NULL ORDER BY t""",
            (SITE, int(t[0]), int(t[-1])),
        ).fetchall()
    q = {
        k: v
        for k, v, f, u, b in vals
        if f in ("Approved", "Provisional") and u == "m3/s"
    }
    return np.array([q.get(k, np.nan) for k in t]), dict(
        n=len(q),
        digest=hashlib.sha256(repr(vals).encode()).hexdigest(),
        fetched_min=min((v[-1] for v in vals), default=None),
        fetched_max=max((v[-1] for v in vals), default=None),
    )


def source(issue, point="FPOC1", kind="single"):
    if kind == "single":
        fn = P / (issue + ".zip")
        m = json.loads(fn.with_suffix(".json").read_text())
        b = fn.read_bytes()
        assert hashlib.sha256(b).hexdigest() == m["sha256"]
        name, allpts = cnrfc.parse(b, [point])
        assert name == issue
        d = allpts.get(point, [])
        t = np.array([v.t for v in d])
        q = np.array([v.value for v in d])
        pub = parsedate_to_datetime(m["modified"]).timestamp()
    else:
        g = ("Upper" if point == "WLKC1" else "Lower") + "Sacramento"
        folder = next((P / g / issue).glob("*/receipt.json")).parent
        a = hefs.load(folder, [point])
        t = np.array(a.forecast.targets)
        q = np.array(a.forecast.flows[point], float)
        pub = a.receipt.source_modified_at
        if kind == "median":
            q = np.median(q, axis=1)
        else:
            k = max(1, int(q.shape[1] / 10))
            q = np.sort(q, axis=1)[:, k:-k].mean(axis=1)
    if not len(t) or not np.all(np.diff(t) == 3600) or not np.isfinite(q).all():
        raise ValueError("incomplete time series " + point)
    return t, q, int(pub)


def center(q):
    z = np.full(len(q), np.nan)
    z[50:-49] = np.convolve(q, np.ones(100) / 100, mode="valid")
    return z


def raw_extension(t, prior, issue):
    x, q, pub = source(issue)
    assert t[J] >= x[0] and t[J] < x[-1] and len(prior) == J + 1
    f = np.interp(t, x, q, left=np.nan, right=np.nan)
    m, k = delta.extend(
        prior.tolist(),
        [v if np.isfinite(v) else None for v in f],
        J,
        len(t),
        delta.BLEND,
    )
    assert x[-1] == t[k]
    return np.array(m), k, pub


def get_input(issue, start, n):
    t = start + np.arange(-J, n + 50) * STEP
    q, m = observations(t[: J + 1])
    if not np.isfinite(q).all():
        raise ValueError(f"{np.isfinite(q).sum()} of {len(q)} pre-issue records")
    series, k, pub = raw_extension(t, q, issue)
    h = (t - start) / 3600
    return t, h, q, m, series, k, pub


def summarize(u, v, mask):
    keep = mask & np.isfinite(u + v)
    d = (u - v)[keep]
    return dict(
        n=int(keep.sum()),
        total=int(mask.sum()),
        **(
            dict(
                mean=float(u[keep].mean()),
                obs=float(v[keep].mean()),
                rmse=float(np.sqrt(np.mean(d * d))),
                bias=float(d.mean()),
                peak=float(np.max(abs(d))),
                net_Mm3=float(d.sum() * 0.0009),
            )
            if len(d)
            else {}
        ),
    )


def audit():
    n = 332 * 4
    res = {}
    for issue in ["2026111912", "2026111818", "2026111812", "2026111712"]:
        t, h, q, meta, r, k, pub = get_input(issue, FROZEN, n)
        c = center(r)
        a = water(h[: J + n + 1])
        mask = (h > 0) & (h <= 332)
        obs, m = observations(t)
        z = np.full(len(h), np.nan)
        z[: len(a)] = a
        res[issue] = dict(
            cutoff=FROZEN,
            modified=pub,
            lag_h=(pub - FROZEN) / 3600,
            history=meta,
            verify=m,
            final=r[k],
            last=h[k],
            last_shift=h[np.flatnonzero(np.diff(a) != 0)[-1] + 1],
            post=float(a[-1]),
            input={
                b: summarize(c, z, mask & (h > lo))
                for b, lo in [("full", 0), ("past_blend", 37), ("tail", h[k])]
            },
            errors={
                b: {
                    key: summarize(z, val, mask & (h > lo) & (h <= hi))
                    for key, val in [("instant", obs), ("smoothed", center(obs))]
                }
                for b, lo, hi in [
                    ("first5", 0, 120),
                    ("week1", 0, 168),
                    ("week2", 168, 332),
                    ("direct", 0, h[k]),
                    ("tail", h[k], 332),
                ]
            },
        )
        print(
            issue,
            res[issue]["input"]["full"],
            res[issue]["input"]["past_blend"]["peak"],
        )
    Path("freeport-origin.json").write_text(
        json.dumps(res, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    audit()
