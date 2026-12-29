"""Historical Delta water accounts and the Freeport proxy. No operational data."""

import json
import os
from collections import Counter
from datetime import UTC, date, datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from daily_table import ROOT

DAY = timedelta(days=1)
START = date(2024, 1, 1)
STOP = date(2024, 9, 17)
CFS = 0.3048**3
FIELDS = ("SAC", "TOT", "EXPORTS", "CD", "OUT")
SLICES = ("01-01", "02-15", "03-31", "05-15", "06-29", "08-13")
CLOCKS = {
    "fixed_pst": timezone(timedelta(hours=-8)),
    "pacific": ZoneInfo("America/Los_Angeles"),
}
FLOW = Path(os.environ["RESEARCH"]) / "build" / "bay" / "discharge"
ALLOWED = {2021, 2023, 2024}
STORE = Path(os.environ["ST"])


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def store(name, obj):
    Path(name + ".json").write_text(
        json.dumps(
            obj, indent=2, sort_keys=True, allow_nan=False, default=lambda x: x.item()
        )
        + "\n"
    )


def midnight(d, tz):
    return int(datetime(d.year, d.month, d.day, tzinfo=tz).timestamp())


def day_range(a, b):
    return [a + i * DAY for i in range((b - a).days)]


def dayflow():
    src = json.loads(Path("dayflow-api.json").read_bytes())
    study = {}
    rows = {}
    for water_year in (2021, 2022, 2023, 2024):
        path = ROOT / f"wy{water_year}.json"
        assert sha(path) == src[str(water_year)]["sha256"]
        data = json.loads(path.read_bytes())["result"]
        ids = set()
        for record in data["records"]:
            text = record["Date"].strip()
            d = (
                date.fromisoformat(text)
                if "-" in text
                else datetime.strptime(text, "%m/%d/%Y").date()
            )
            assert int(record["Year"]) == d.year and int(record["Mo"]) == d.month
            assert d not in ids
            ids.add(d)
            if d.year not in ALLOWED:
                continue
            assert d not in rows
            values = {key: float(record[key].replace(",", "")) for key in FIELDS}
            assert all(np.isfinite(list(values.values())))
            rows[d] = values
        assert ids == set(
            day_range(date(water_year - 1, 10, 1), date(water_year, 10, 1))
        )
        study[water_year] = {
            "complete_dates": len(ids),
            "eligible_days": sum(d.year in ALLOWED for d in ids),
        }
    assert all(d.year in ALLOWED and d < date(2024, 10, 1) for d in rows)
    residual = np.array(
        [r["TOT"] - r["EXPORTS"] - r["CD"] - r["OUT"] for r in rows.values()]
    )
    summary = {
        "resources": study,
        "columns": FIELDS,
        "n": len(rows),
        "max_abs_water_accounting_cfs": float(abs(residual).max()),
        "mean_abs_water_accounting_cfs": float(abs(residual).mean()),
        "outside_two_cfs": int((abs(residual) > 2).sum()),
        "years": {},
    }
    for y in sorted(ALLOWED):
        subset = sorted(d for d in rows if d.year == y)
        z = np.array([rows[d]["OUT"] for d in subset]) * CFS
        summary["years"][y] = {
            "n": len(subset),
            "start": str(subset[0]),
            "end": str(subset[-1]),
            "min_out_m3s": float(z.min()),
            "max_out_m3s": float(z.max()),
            "n_reverse": int((z < 0).sum()),
            "n_zero": int((z == 0).sum()),
        }
    return rows, summary


def discharge():
    values = {}
    history = {}
    clocks = []
    marks = Counter()
    approvals = Counter()
    duplicates = 0
    latest = []
    skipped = 0
    missing = 0
    dates = day_range(START, STOP)
    a, b = midnight(START, UTC), midnight(STOP, UTC)
    for suffix in SLICES:
        path = FLOW / f"11447650_2024-{suffix}.json"
        stream = json.loads(path.read_bytes())
        assert stream["type"] == "FeatureCollection"
        n = 0
        for item in stream["features"]:
            info = item["properties"]
            t = datetime.fromisoformat(info["time"])
            assert t.utcoffset() == timedelta()
            stamp = int(t.timestamp())
            if not a <= stamp < b:
                skipped += 1
                continue
            assert (
                info["monitoring_location_id"] == "USGS-11447650"
                and info["parameter_code"] == "00060"
            )
            assert (
                info["statistic_id"] == "00011" and info["unit_of_measure"] == "ft^3/s"
            )
            assert stamp % 900 == 0 and stamp == t.timestamp()
            rev = info["last_modified"]
            if rev:
                r = datetime.fromisoformat(rev)
                assert r.utcoffset() == timedelta()
                latest.append(int(r.timestamp()) - stamp)
            grade = info["approval_status"]
            mark = str(info["qualifier"])
            approvals[str(grade)] += 1
            marks[mark] += 1
            n += 1
            try:
                value = float(info["value"])
            except (ValueError, TypeError):
                value = np.nan
            if grade != "Approved" or not np.isfinite(value):
                missing += 1
                continue
            if stamp in values:
                assert values[stamp] == value
                duplicates += 1
            values[stamp] = value
            clocks.append(stamp)
        history[path.name] = {"sha256": sha(path), "accepted_clock_rows": n}
    days = {}
    for name, zone in CLOCKS.items():
        eligible = {}
        for day in dates:
            start, stop = midnight(day, zone), midnight(day + DAY, zone)
            if start < a or stop > b:
                continue
            found = np.array([values.get(ts, np.nan) for ts in range(start, stop, 900)])
            assert len(found) in (92, 96, 100)
            if np.isfinite(found).mean() < 0.9:
                continue
            eligible[day] = {
                "q": np.nanmean(found),
                "n": int(np.isfinite(found).sum()),
                "expected": len(found),
            }
        days[name] = eligible
    assert latest and len(values) > 0
    summary = {
        "files": history,
        "approved_quarter_hours": len(values),
        "qualifier": dict(marks),
        "grades": dict(approvals),
        "duplicated": duplicates,
        "outside_analysis_dates": skipped,
        "missing_or_unapproved": missing,
        "last_modified_minus_sample_days": np.quantile(
            np.array(latest) / 86400.0, [0, 0.5, 1]
        ).tolist(),
        "last_modified_after_one_day": int((np.array(latest) > 86400).sum()),
        "first": datetime.fromtimestamp(min(clocks), UTC).isoformat(),
        "last": datetime.fromtimestamp(max(clocks), UTC).isoformat(),
    }
    return days, summary


def compare(x, y):
    delta = x - y
    return {
        "n": len(x),
        "mean_reference_m3s": float(y.mean()),
        "bias_m3s": float(delta.mean()),
        "mae_m3s": float(abs(delta).mean()),
        "rmse_m3s": float(np.sqrt((delta**2).mean())),
        "wrong_sign": int((np.sign(x) != np.sign(y)).sum()),
        "mean_absolute_fraction": float(abs(delta).mean() / abs(y).mean()),
    }


def paired(name, series, prior):
    dates = sorted(set(series) & set(prior))
    assert len(dates) >= 60
    all_values = {
        d: np.array([series[d]["q"], prior[d]["SAC"], prior[d]["OUT"]]) * CFS
        for d in dates
    }
    stored = []
    periods = {}
    q0, q1 = np.quantile([a[2] for a in all_values.values()], [0.25, 0.75])
    for n in (1, 3):
        eligible = [
            d for d in dates if all(d - i * DAY in all_values for i in range(n))
        ]
        q, s, o = np.stack(
            [
                np.mean([all_values[d - i * DAY] for i in range(n)], axis=0)
                for d in eligible
            ]
        ).T
        origin = np.array([all_values[d][2] for d in eligible])
        bands = {}
        for key, mask in (
            ("all", np.ones(len(q), bool)),
            ("high", origin >= q1),
            ("low", origin <= q0),
        ):
            assert mask.any()
            bands[key] = {
                "freeport_minus_out": compare(q[mask], o[mask]),
                "freeport_minus_sac": compare(q[mask], s[mask]),
                "sac_minus_out": compare(s[mask], o[mask]),
            }
        periods[str(n)] = bands
        for d, x, y, z in zip(eligible, q, s, o, strict=True):
            stored.append(
                [
                    d.isoformat(),
                    n,
                    series[d]["n"],
                    series[d]["expected"],
                    x - z,
                    x - y,
                    y - z,
                ]
            )
    result = {
        "clock": name,
        "common_days": len(dates),
        "from": str(dates[0]),
        "to": str(dates[-1]),
        "out_quartiles_m3s": [q0, q1],
        "days": periods,
        "proxy_pass": periods["1"]["all"]["freeport_minus_out"][
            "mean_absolute_fraction"
        ]
        <= 0.10,
    }
    return result, stored


def main():
    rates, ref = dayflow()
    history, metadata = discharge()
    store("outflow-audit", {"dayflow": ref, "freeport": metadata})
    print(
        "water-accounting residual ft³/s",
        ref["max_abs_water_accounting_cfs"],
        ref["outside_two_cfs"],
        flush=True,
    )
    assert ref["outside_two_cfs"] == 0
    checks = {}
    errors = {}
    for key, series in history.items():
        row, observations = paired(key, series, rates)
        checks[key] = row
        errors[key] = observations
        print(
            key,
            row["common_days"],
            row["proxy_pass"],
            row["days"]["1"]["all"]["freeport_minus_out"],
        )
    store("outflow-comparison", checks)
    store(
        "outflow-pairs",
        {
            "columns": [
                "date",
                "span_days",
                "n_endpoint_day",
                "expected_endpoint_day",
                "freeport_out_m3s",
                "freeport_sac_m3s",
                "sac_out_m3s",
            ],
            "rows": errors,
        },
    )
    # Time stamp is the exclusive end of the named day, not publication.
    sorted_dates = sorted(rates)
    np.savez_compressed(
        STORE / "outflow.npz",
        end_utc=np.array(
            [midnight(d + DAY, CLOCKS["fixed_pst"]) for d in sorted_dates]
        ),
        dates=np.asarray([d.isoformat() for d in sorted_dates]),
        out=np.array([rates[d]["OUT"] for d in sorted_dates]) * CFS,
    )


if __name__ == "__main__":
    main()
