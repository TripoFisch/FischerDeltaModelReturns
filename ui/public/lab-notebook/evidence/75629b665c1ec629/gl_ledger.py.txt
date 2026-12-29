"""Gauge consistency and published operations kept separate from predictors."""

import re

import numpy as np

from gl_source import (
    CFS,
    DAY,
    HERE,
    OF,
    YEARS,
    H,
    blocks,
    delay,
    iso,
    openings,
    read,
    report,
    save,
    utc,
)


def median(v):
    x = v[np.isfinite(v)]
    return np.median(x) if x.size else None


def daily(series):
    data = series.reshape(-1, 24)
    count = np.isfinite(data).sum(axis=1)
    return np.where(count >= 18, np.nansum(data, axis=1) / np.maximum(1, count), np.nan)


def notices():
    calendar = {}
    for line in (HERE / "notices.md").read_text(encoding="utf8").splitlines():
        if not line.startswith("| ["):
            continue
        cols = [s.strip() for s in line.split("|")[1:-1]]
        assert len(cols) == 8
        date = re.fullmatch(
            r"\[(\d{4}-\d{2}-\d{2})\]\((https://water.ca.gov/News/Blog/[^ )]+)\)",
            cols[0],
        )
        original = date[1]
        for j in (0, 4):
            at = original if j == 0 else cols[j]
            if at == "—":
                continue
            assert at not in calendar and at >= original
            values = {
                k: int(n) if n != "—" else None
                for k, n in zip(
                    ("low", "outlet", "total"), cols[j + 1 : j + 4], strict=True
                )
            }
            consistent = (
                None
                if None in values.values()
                else values["total"] == values["low"] + values["outlet"]
            )
            calendar[at] = {
                "posted": original,
                "announced": at > original,
                "values": values,
                "consistent": consistent,
            }
    assert len(calendar) == 42
    assert sum(e["consistent"] is False for e in calendar.values()) == 1
    return calendar


def operations(y, t, a):
    # DWR describes California dates. Use the literal publication day
    # in PDT in these three summer windows, plus the first six hours after.
    rows = {}
    for date, news in notices().items():
        if not date.startswith(str(y)):
            continue
        start = utc(date) + 7 * H
        same = (t >= start) & (t < start + DAY)
        near = (t >= start + DAY) & (t < start + DAY + 6 * H)
        comparison = {}
        for k in ("total", "low", "outlet", "flow", "branch"):
            series = a[k][same] / CFS
            valid = series[np.isfinite(series)]
            comparison[k] = {
                "n": len(valid),
                "median": median(series),
                "mean": valid.mean() if len(valid) >= 18 else None,
                "local_noon": median(a[k][t == start + 12 * H] / CFS),
                "following_6h": median(a[k][near] / CFS),
            }
        rows[date] = news | {"gauges": comparison}
    output = {"days": rows}
    for fixed, name in ((False, "same"), (True, "later")):
        z = [d for d in rows.values() if d["announced"] == fixed]
        out = {}
        for metric in ("mean", "local_noon", "following_6h"):
            obs = [
                line
                for line in z
                if line["gauges"]["total"][metric] is not None
                and line["gauges"]["branch"][metric] is not None
            ]

            def compare(key, entries, field):
                expected = key if key in ("low", "outlet") else "total"
                return report(
                    np.array(
                        [
                            d["gauges"][key][field] - d["values"][expected]
                            for d in entries
                            if d["gauges"][key][field] is not None
                            and d["values"][expected] is not None
                        ]
                    )
                )

            out[metric] = {
                k: compare(k, obs, metric)
                for k in ("total", "low", "outlet", "branch", "flow")
            }
        output[name] = out
    return output


def summaries(t, a, q):
    difference = a["branch"] - a["total"]
    active = np.isfinite(difference)
    inferred = (a["total"] - a["low"]) / CFS
    mismatch = abs(difference) > 0.1 * a["total"]
    base = {
        "hour": report(difference),
        "day": report(daily(difference)),
        "low_agreement": report(a["barrier"] - a["volume"]),
        "above_ten": mismatch.sum(),
        "flagged": ((q["branch"] | q["total"]) & mismatch).sum(),
    }
    primary = np.nanargmax(abs(difference))
    base["worst"] = {
        "when": iso(t[primary]),
        "cfs": {
            k: a[k][primary] / CFS if np.isfinite(a[k][primary]) else None
            for k in ("low", "outlet", "total", "flow", "branch")
        },
    }
    segments = []
    for i in blocks(t, mismatch):
        z = inferred[i]
        valid = i[i + 3 < len(t)]
        same = np.isfinite(a["flow"][valid + 3])
        check = valid[same]
        segments.append(
            {
                "first": iso(t[i[0]]),
                "last": iso(t[i[-1]]),
                "hours": len(i),
                "departure_m3": difference[i].sum() * H,
                "inferred_outlet_cfs": [z.min(), np.median(z), z.max()],
                "reported_outlet_cfs": np.quantile(
                    a["outlet"][i] / CFS, [0.0, 0.5, 1.0]
                ).tolist(),
                "gridley_3h": {
                    k: report(a[k][check] - a["flow"][check + 3])
                    for k in ("branch", "total")
                },
            }
        )
    base["segments"] = segments
    offsets = {}
    for h in (-24, -12, -6, -3, -2, -1, 0, 1, 2, 3, 6, 12, 24):
        for k in ("low", "outlet", "branch"):
            alt = delay(a[k], h)
            if k != "branch":
                alt = alt + a["low" if k == "outlet" else "outlet"]
            take = active & np.isfinite(alt)
            offsets[f"{k}_{h}"] = {
                "baseline": report(difference[take]),
                "delayed": report((alt - a["total"])[take]),
            }
    base["offsets"] = offsets
    base["clock"] = {
        "outlet_disagreement_over_10pct": mismatch.sum(),
        "available": active.sum(),
    }
    return base


def audit(y):
    t, a, q, _, _, _, meta = openings(y)
    s = summaries(t, a, q)
    reference = read(f"balance-{y}", OF)
    assert s["worst"]["when"] == reference["largest_utc"]
    assert s["hour"]["n"] == reference["available"]
    for k, v in s["hour"].items():
        assert abs(v - reference["conversion"]["total_hour"][k]) < 1e-10
    assert s["above_ten"] == reference["difference_over_10pct"]
    ti, ai, qi, *_ = openings(y, True)
    ci = summaries(ti, ai, qi)
    save(f"release-{y}", {"fixed": s, "civil": ci})
    save(f"support-{y}", meta)
    save(f"notices-{y}", operations(y, t, a))


if __name__ == "__main__":
    for year in YEARS:
        audit(year)
