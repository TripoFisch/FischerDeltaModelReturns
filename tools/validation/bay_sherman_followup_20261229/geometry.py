"""Inventory of existing mobile and potentially floodable volume. No model changes."""

from datetime import UTC, datetime

import numpy as np

from source import CASES, ST, WATER, digest, finish, read, verify

CH = (281, 282, 283, 285, 286, 295, 296, 297, 299, 301)
PORT = (354, 355, 461, 467, 47)
INT = (459, 460, 462, 470, 471)


def ledger(c, m):
    with np.load(WATER / (c + "-original-water.npz")) as z:
        assert tuple(z["keys"][:10]) == CH
        v = z["volume"][:, :10].astype(float)
        flux = z["flux"][:, :10].astype(float)
        t = z["time"]
    d = datetime.fromtimestamp(float(t[0]) - 300, UTC)
    assert (
        d.strftime("%b%d").lower() == c
        and d.year == 2026
        and d.hour == (12 if c == "nov19" else 8)
    )
    assert np.all(np.diff(t) == 300) and len(t) == len(flux) == (
        3984 if c == "nov19" else 4032
    )
    r = [m[str(k)] for k in CH]
    nodes = np.array([a[side + "_node"] for side in ("from", "to") for a in r])
    assert set(nodes) == set(PORT + INT) and all(sum(nodes == n) == 1 for n in PORT)
    ids = np.array([(PORT + INT).index(n) for n in nodes])
    length = np.array([a["represented_m"] for a in r])
    fringe = np.array(
        [(1 - a["open_fraction"]["positive"]) if a["seasonal"] else 0 for a in r]
    )
    raw = 300 * np.c_[flux[:, :, 0], -flux[:, :, 1]]
    eye = np.eye(len(CH))
    rows = np.vstack([np.c_[eye, eye]] + [np.float64(nodes == n) for n in INT])
    rhs = np.column_stack([np.diff(v, axis=0), np.zeros((len(t), len(INT)))])
    res = raw @ rows.T - rhs
    adjustment = res @ np.linalg.pinv(rows).T
    x = raw - adjustment
    err = abs(x @ rows.T - rhs)
    prior = read("pumping.json")[c]
    flows = {
        "east": raw[:, 0],
        "west": raw[:, 4],
        "cross": -raw[:, 15],
        "lower_east": -raw[:, 12],
        "lower_west": -raw[:, 18],
        "lower_broad": -raw[:, 13],
    }
    net = max(
        abs((y / 300).mean() - prior["mean_m3_s"][k]["net"]) for k, y in flows.items()
    )
    daily = read(c + "-original-hydro.json")["daily_store_m3"]
    rate = abs(np.diff(v, axis=0)).sum(0) * 144 / len(t)
    exchange = max(abs(q - daily[str(k)]) for q, k in zip(rate, CH))
    initial = abs(v[0].sum() - read(c + "-labels.json")["0"]["input_m3"][0])
    flips = int(((raw * x < 0) & (abs(raw) > 1e-7)).sum())
    assert (
        err.max() < 1e-7
        and initial < 1e-5
        and exchange < 1e-5
        and net < 1e-8
        and flips == 0
    )
    low = v.min(0)
    high = v.max(0)
    cap = high - low
    arms = {
        "fixed": fringe * cap * v / high,
        "dynamic": fringe * (v - low),
        "unmasked": v - low,
    }
    stats = {}
    for k, s in arms.items():
        mobile = v - s
        assert s.min() >= 0 and mobile.min() > 0 and abs(mobile + s - v).max() < 1e-7
        stats[k] = {
            "mean_m3": s.mean(0).tolist(),
            "max_m3": s.max(0).tolist(),
            "minimum_mobile_m3": mobile.min(0).tolist(),
            "daily_m3": (abs(np.diff(s, axis=0)).sum(0) * 144 / len(t)).tolist(),
        }
    private = ST / (c + ".npz")
    np.savez(private, x=x, v=v, ids=ids, length=length, fringe=fringe)
    return {
        "start_utc": d.isoformat(),
        "hours": len(t) / 12,
        "initial_m3": v[0].sum(),
        "min_m3": low.tolist(),
        "max_m3": high.tolist(),
        "daily_m3": rate.tolist(),
        "max_initial_difference_m3": initial,
        "max_net_difference_m3_s": net,
        "max_daily_difference_m3": exchange,
        "sign_flips": flips,
        "raw_peak_m3": abs(res).max(),
        "adjustment_l1": abs(adjustment).sum() / abs(raw).sum(),
        "peak_adjustment_m3_s": abs(adjustment).max() / 300,
        "closure_peak_m3": err.max(),
        "closure_relative": err.sum() / abs(raw).sum(),
        "allocation": stats,
        "private_sha256": digest(private),
    }


if __name__ == "__main__":
    verify("geometry")
    m = read("habitat.json")["routes"]
    for k in CH:
        a = m[str(k)]
        a["seasonal"] = (
            a["open_fraction"]["positive"] < 0.6 and a["dem_m_p10_median_p90"][2] > 0
        )
    assert [k for k in CH if m[str(k)]["seasonal"]] == [296, 301]
    assert all(m[str(k)]["open_fraction"]["strong"] == 1 for k in (283, 299))
    finish(
        "geometry",
        {
            "channels": CH,
            "ports": PORT,
            "junctions": INT,
            "axes": {str(k): m[str(k)] for k in CH},
            "dates": {c: ledger(c, m) for c in CASES},
        },
    )
