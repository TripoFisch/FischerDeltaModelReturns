"""Compare agency water-balance estimates and their daily reporting clocks."""

import json
import math
import os
import tomllib
from collections import Counter
from contextlib import chdir
from datetime import date
from pathlib import Path
from unittest.mock import patch

import account as a
import numpy as np
from fdmr_adapters import cdec

from daily_receipts import LAB, WINDOWS

SHOAL = Path(os.environ["SHOAL"])
BANK = Path(os.environ["BANK"])
CFG = Path(os.environ["ROOT"]) / "regions/sf-bay-delta/bay.toml"
OFFSETS = tuple(range(-2, 3))


def read(path):
    return json.loads(path.read_bytes())


def forecast_input():
    cfg = tomllib.loads(CFG.read_text())["extension"]["outflow"]
    assert cfg == {
        "source": "cdec",
        "site": "DTO",
        "duration": "D",
        "parameter": "net_outflow",
    }
    sens = cdec.SENSORS[cfg["parameter"]]
    assert sens.number == 23 and sens.unit == "m3/s" and sens.convert["CFS"](1) == a.CFS
    return cfg, sens


def water():
    with chdir(SHOAL), patch.object(a, "ROOT", BANK / "dayflow-api"):
        rows, audit = a.dayflow()
        assert (
            json.loads(json.dumps(audit)) == read(Path("outflow-audit.json"))["dayflow"]
        )
    assert audit["outside_two_cfs"] == 0
    return {d: r["OUT"] * a.CFS for d, r in rows.items()}


class Offline:
    """Give the adapter exactly the cached rows. Keep date clipping in the adapter."""

    def __init__(self, rows):
        self.rows = rows
        self.calls = 0

    def get_json(self, query):
        assert query.startswith(cdec.BASE + "?Stations=DTO&SensorNums=23&dur_code=D&")
        self.calls += 1
        return self.rows

    def put_values(self, source, site, var, unit, values):
        assert (source, site, var, unit) == ("cdec", "DTO", "net_outflow", "m3/s")
        self.kept = {v.t: v.value for v in values}
        assert len(self.kept) == len(values)
        return len(self.kept)


def reporting(day, value):
    fixed = a.midnight(day, a.CLOCKS["fixed_pst"])
    assert value == fixed
    return {
        k: str(int(a.midnight(day + a.DAY, v) - value)) for k, v in a.CLOCKS.items()
    }


def dto():
    cfg, s = forecast_input()
    receipt = read(Path("dto-requests.json"))
    assert set(receipt) == {w[0][:4] for w in WINDOWS}
    values = {}
    records = {}
    for first, last in WINDOWS:
        meta = receipt[first[:4]]
        path = LAB / ("dto-" + first[:4] + ".json")
        assert (
            meta["status"] == 200
            and a.sha(path) == meta["sha256"]
            and meta["file"] == path.name
        )
        assert meta["params"] == {
            "Stations": "DTO",
            "SensorNums": 23,
            "dur_code": "D",
            "Start": first,
            "End": last,
        }
        rows = read(path)
        lo, hi = date.fromisoformat(first), date.fromisoformat(last) + a.DAY
        flags, strings, statuses = Counter(), Counter(), Counter()
        advance = {name: Counter() for name in a.CLOCKS}
        same = 0
        rejected = []
        seen = {}
        candidates = {}
        duplicate = 0
        for item in rows:
            assert (
                item["stationId"] == "DTO"
                and item["durCode"] == "D"
                and item["SENSOR_NUM"] == 23
            )
            assert item["sensorType"] == "OUTFLOW" and item["units"] == "CFS"
            stamp = cdec.to_utc(item["date"])
            clock = cdec.to_utc(item["obsDate"])
            same += int(stamp == clock)
            d = date.fromisoformat(cdec.day(stamp))
            assert lo <= d < hi
            for name, offset in reporting(d, stamp).items():
                advance[name][offset] += 1
            v = item["value"]
            flag = (item["dataFlag"] or "").strip()
            flags[repr(item["dataFlag"])] += 1
            strings[type(v).__name__] += 1
            if stamp in seen:
                assert seen[stamp] == item, "conflicting duplicate"
                duplicate += 1
                continue
            seen[stamp] = item
            state = "valid"
            if v is None or v in cdec.MISSING:
                state = f"missing {v}"
            elif (
                not isinstance(v, (float, int))
                or isinstance(v, bool)
                or not math.isfinite(v)
            ):
                state = "nonnumeric"
            elif not s.plausible[0] <= v * a.CFS <= s.plausible[1]:
                state = "outside plausible range"
            else:
                candidates[stamp] = (d, v * a.CFS, flag)
            statuses[state] += 1
            if state != "valid":
                rejected.append({"day": str(d), "reason": state})
        adapter = Offline(rows)
        count = cdec.CdecAdapter(adapter, adapter).fetch_values(
            cfg["site"],
            cfg["parameter"],
            a.midnight(lo, a.CLOCKS["fixed_pst"]),
            a.midnight(hi, a.CLOCKS["fixed_pst"]),
            cfg["duration"],
        )
        assert count == len(candidates) and set(candidates) == set(adapter.kept), (
            "adapter differs from primary scope"
        )
        for t, (d, v, flag) in candidates.items():
            assert v == adapter.kept[t] and d not in values
            values[d] = (v, flag)
        records[first[:4]] = {
            "rows": len(rows),
            "kept": count,
            "adapter_calls_offline": adapter.calls,
            "duplicate": duplicate,
            "obsDate_equals_date": same,
            "field_names": sorted(set().union(*(r.keys() for r in rows))),
            "types": dict(strings),
            "flags": dict(flags),
            "states": dict(statuses),
            "seconds_before_day_end": {k: dict(v) for k, v in advance.items()},
            "missing_dates": [str(d) for d in a.day_range(lo, hi) if d not in values],
            "rejected": rejected,
            "publication_timestamp": "none supplied",
        }
    return values, records


def metrics(obs, reference, total):
    n = len(obs)
    if not n or total == 0:
        return {"n": n, "possible": total, "passes": False}
    delta = obs - reference
    scale = float(np.mean(abs(reference)))
    relative = float(np.mean(abs(delta)) / scale)
    wrong = int(np.sum(np.sign(obs) != np.sign(reference)))
    return {
        "n": n,
        "possible": total,
        "mean_reference_m3s": float(reference.mean()),
        "bias_m3s": float(delta.mean()),
        "rmse_m3s": float(np.sqrt(np.mean(delta**2))),
        "mae_m3s": float(np.mean(abs(delta))),
        "wrong_sign": wrong,
        "relative": relative,
        "passes": bool(n >= 0.9 * total and relative < 0.10 and not wrong),
    }


def panel(dates, values, reference):
    x, y = np.quantile([reference[d] for d in dates], [0.25, 0.75])
    loc = {
        "all": dates,
        "low": [d for d in dates if reference[d] <= x],
        "high": [d for d in dates if reference[d] >= y],
    }
    result = {}
    for name, allowed in loc.items():
        now = [d for d in allowed if d in values]
        common = [d for d in now if all(d + k * a.DAY in values for k in OFFSETS)]
        size = len(allowed)

        def sample(days, k, count=size):
            return metrics(
                np.array([values[d + k * a.DAY] for d in days]),
                np.array([reference[d] for d in days]),
                count,
            )

        exact = sample(now, 0)
        result[name] = {
            "aligned": exact,
            "clock": {str(k): sample(common, k) for k in OFFSETS},
        }
    return {
        "cuts_m3s": [float(x), float(y)],
        "checks": result,
        "passes": all(v["aligned"]["passes"] for v in result.values()),
    }


def dates_by_year(raw, ref):
    assert set(raw) <= set(ref)
    sizes = {"all": sorted(ref)}
    for y in sorted(a.ALLOWED):
        sizes[str(y)] = sorted(d for d in ref if d.year == y)
    panels = {}
    for which in ("all", "unflagged"):
        values = {d: v for d, (v, flag) in raw.items() if not flag or which == "all"}
        panels[which] = {
            name: panel(dates, values, ref) for name, dates in sizes.items()
        }
    return panels


def outliers(raw, ref):
    differences = {d: v - ref[d] for d, (v, _) in raw.items()}

    def values(d):
        return {
            "date": str(d),
            "dto_minus_dayflow_m3s": differences.get(d),
            "flag": raw[d][1] if d in raw else None,
        }

    rows = []
    for d, r in sorted(differences.items()):
        if abs(r) <= 100.0:
            continue
        index = [d - a.DAY, d, d + a.DAY]
        pair = [differences.get(index[i]) for i in (0, 2)]
        isolated = all(v is not None and abs(v) <= 100.0 for v in pair)
        rows.append({"isolated": isolated, "days": [values(k) for k in index]})
    return {
        "n": len(rows),
        "isolated": sum(rec["isolated"] for rec in rows),
        "over_100": rows,
    }


def main():
    assert not Path("comparison.json").exists()
    for line in Path("clock.sha256").read_text().splitlines():
        digest, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == digest
    d, q = dto()
    reference = water()
    summary = dates_by_year(d, reference)
    details = outliers(d, reference)
    support = all(x["passes"] for v in summary.values() for x in v.values())
    for key, row in summary["all"].items():
        print(key, row["passes"], row["checks"]["all"]["aligned"], flush=True)
    print(
        "large discrepancies", details["n"], details["isolated"], "supported", support
    )
    a.store("breaks", details)
    a.store(
        "comparison",
        {
            "program": a.sha(Path("clock.sha256")),
            "config": a.sha(CFG),
            "adapter": a.sha(Path(cdec.__file__)),
            "receipts": q,
            "panels": summary,
            "breaks_sha256": a.sha(Path("breaks.json")),
            "passes": support,
        },
    )


if __name__ == "__main__":
    main()
