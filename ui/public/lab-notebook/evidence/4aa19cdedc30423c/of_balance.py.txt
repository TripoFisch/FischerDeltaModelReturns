"""Measured pathways and known warm days. No values here enter a forecast."""

from __future__ import annotations

import sys
from datetime import UTC, datetime

import numpy as np
from hp_measures import metric
from prepare_spawn import average, times, weather
from source_hours import DAY, H, stamp

from of_fetch import save
from of_models import invert
from of_sources import CFS, unpack

HOT = {2024: (16, 17), 2026: (15, 16, 17)}


def date(t):
    return datetime.fromtimestamp(int(t), UTC).strftime("%Y-%m-%d")


def offsets(x, h):
    if h == 0:
        return x
    v = np.full_like(x, np.nan).ravel()
    if h > 0:
        v[h:] = x.ravel()[:-h]
    else:
        v[:h] = x.ravel()[-h:]
    return v.reshape(x.shape)


def volumes(x, y):
    ok = np.isfinite(x + y)
    v = metric(x - y, ok)
    if v:
        v["relative_l1"] = np.sum(abs(x[ok] - y[ok])) / np.sum(abs(y[ok]))
    return v


def compare(a):
    target = a["THA"]
    dam = a["TFB20"]
    hatch = a["ORF20"]
    release = a["TAB272"]
    vol = a["TFB46"]
    mask = np.isfinite(target + dam + hatch + release)
    account = dam + hatch + release
    candidates = {
        "only": release,
        "fixed": release + 600 * CFS,
        "no_hatch": release + dam,
        "both": account,
    }
    for h in (-2, -1, 1, 2, 4, 6, 8, 10, 12, 18, 24):
        candidates["low_" + str(h)] = release + offsets(dam + hatch, h)
        if abs(h) <= 2:
            candidates["release_" + str(h)] = offsets(release, h) + dam + hatch
    common = np.where(mask, target, np.nan)
    result = {}
    for k, f in candidates.items():
        ok = np.isfinite(common + f)
        p, q = (np.where(ok, z, np.nan) for z in (f, target))
        base = np.isfinite(common + f + account)
        result[k] = {
            "hourly": volumes(p, q),
            "daily": volumes(average(p), average(q)),
            "control_same_hours": metric(account - target, base),
        }
    closures = {
        "dam_hour": volumes(vol, dam),
        "dam_day": volumes(vol / 24, dam),
        "total_hour": volumes(account, common),
        "total_day": volumes(dam + hatch + release / 24, common),
        "total_day_no_hatch": volumes(dam + release / 24, common),
    }
    assert closures["dam_hour"]["relative_l1"] * 10 < closures["dam_day"]["relative_l1"]
    q = account - target
    peak = np.nanargmax(abs(q))
    point = np.unravel_index(peak, q.shape)
    mismatch = np.isfinite(q) & (abs(q) > 0.1 * target)
    storage = np.diff(a["TAB15"].ravel()) / H
    return {
        "conversion": closures,
        "split": result,
        "difference_over_10pct": mismatch.sum(),
        "largest": {k: a[k][point] for k in ("THA", "TFB20", "TAB272", "ORF20")},
        "largest_index": list(point),
        "measured_storage_change_m3s_p10_50_90": np.nanquantile(
            storage, [0.1, 0.5, 0.9]
        ).tolist(),
        "negative_release": (release < 0).sum(),
        "available": mask.sum(),
    }


def mean(v):
    n = np.isfinite(v)
    return float(v[n].mean()) if n.any() else None


def spells(y, dates, water):
    if y not in HOT:
        return {}
    days = HOT[y]
    event = stamp(f"{y}-06-{days[0]}")
    s = np.searchsorted(dates, event)
    assert dates[s] == event
    t = times(y)
    met = weather(y)
    d = {k: average(v) for k, v in water.items() if not k.endswith("flag")}
    low = d["TFB20"] + d["ORF20"]
    ret = d["TAB272"]
    share = np.divide(
        ret, low + ret, out=np.full_like(ret, np.nan), where=(low + ret) > 0
    )
    d["low"] = low
    d["return_share"] = share
    d["release_balance"] = low + ret - d["THA"]
    d["inferred_return"] = invert(d["FTA"], d["FRA"], low, ret)
    d["inversion_uncertainty"] = np.where(
        np.isfinite(d["inferred_return"]),
        np.divide(
            0.3 * (2 - share), share, out=np.full_like(share, np.nan), where=share > 0
        ),
        np.nan,
    )
    d["hatch_to_riffle"] = d["FRA"] - d["ORF25"]
    d["merge"] = d["FTA"] - d["FRA"]
    d["downstream"] = d["GRL"] - d["FTA"]
    d["residence_days"] = np.divide(
        d["TAB15"], ret * DAY, out=np.full_like(ret, np.nan), where=ret > 0
    )
    sites = (
        "ORF25",
        "WQ425",
        "WQ525",
        "FRA",
        "FTA",
        "FOW",
        "GRL",
        "GQ",
        "THA",
        "TFB20",
        "ORF20",
        "TAB15",
        "TAB272",
    )

    # The GEFS predictor is an archived forecast, not measured heating.
    def row(i):
        eligible = np.flatnonzero((t < dates[i]) & (t >= dates[i] - 14 * DAY))
        lead = (dates[i] - t[eligible]) // DAY
        return {
            "end08": date(dates[i]),
            "day": {k: v[i] if np.isfinite(v[i]) else None for k, v in d.items()},
            "samples": {k: int(np.isfinite(water[k][i]).sum()) for k in sites},
            "flagged": {k: int(water[k + "flag"][i].sum()) for k in sites},
            "issued_air_mean": mean(met[eligible, lead]),
            "issues": len(eligible),
        }

    return {
        "daily": [row(i) for i in range(s - 7, s + len(days))],
        "before": {k: mean(v[s - 7 : s]) for k, v in d.items()},
        "during": {k: mean(v[s : s + len(days)]) for k, v in d.items()},
    }


def run(y):
    if y == 2026:
        from of_lock import selected

        selected()
    dates, a, _ = unpack(y)
    b = compare(a)
    i, j = b["largest_index"]
    b["largest_utc"] = datetime.fromtimestamp(
        int(dates[i] - (23 - j) * H), UTC
    ).isoformat()
    save("balance-" + str(y), b)
    save("periods-" + str(y), spells(y, dates, a))
    print(y, "relative disagreement", b["conversion"]["total_hour"]["relative_l1"])


if __name__ == "__main__":
    run(int(sys.argv[1]))
