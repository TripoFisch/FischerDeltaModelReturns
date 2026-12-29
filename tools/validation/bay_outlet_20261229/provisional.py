"""Keep provisional discharge separate, with explicit equipment exclusions."""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import account as a
import numpy as np

import dto
import gauges as g

DUTCH = "11313433"
OPTIONS = ("all_four", "without_dutch_sensitivity", "double_dutch_sensitivity")


def dutch(records):
    values = {}
    conflicts = set()
    flags = Counter()
    for name, receipt in records.items():
        data = dto.read(a.FLOW / name)
        assert (
            data["type"] == "FeatureCollection"
            and len(data["features"]) == receipt["rows"]
        )
        for row in data["features"]:
            p = row["properties"]
            assert p["monitoring_location_id"] == "USGS-" + DUTCH
            assert p["parameter_code"] == "00060" and p["statistic_id"] == "00011"
            assert p["unit_of_measure"] == "ft^3/s"
            assert p["approval_status"] == "Provisional"
            t = datetime.fromisoformat(p["time"])
            assert t.utcoffset() == timedelta()
            k = int(t.timestamp())
            assert t.timestamp() == k and k % 900 == 0
            if not g.FROM <= k < g.UNTIL:
                continue
            mark = p["qualifier"]
            flags[str(mark)] += 1
            if mark == ["EQUIP"]:
                assert p["value"] is None
                continue
            assert mark in (None, ["ESTIMATED"]) and p["value"] is not None
            x = float(p["value"]) * a.CFS
            assert np.isfinite(x)
            pair = (x, mark is None)
            if k in values and values[k] != pair:
                conflicts.add(k)
            values[k] = pair
    for k in conflicts:
        values.pop(k, None)
    by_time = np.array([values.get(int(t), (np.nan, False)) for t in g.STAMP])
    both = np.stack((by_time[:, 0], np.where(by_time[:, 1], by_time[:, 0], np.nan)))
    record = {
        "observations": len(values),
        "flags": dict(flags),
        "conflicts": len(conflicts),
        "without_estimates": int(np.isfinite(both[1]).sum()),
        "approval": "Provisional",
    }
    return both, record


def channel_stack():
    receipt = g.receipts()
    assert dto.read(Path("four-receipts.json")) == receipt
    audit = dto.read(Path("station-audit.json"))
    assert audit["supported"] is False
    series = []
    for key in g.CASES[:-1]:
        x, s = g.station(key, receipt["sites"][key])
        assert s["retained"] == audit["sites"][key]["retained"]
        assert set(s["qualifiers"]) <= {"None", "['ESTIMATED']"}
        series.append(x)
    assert g.CASES[-1] == DUTCH
    x, report = dutch(receipt["sites"][DUTCH])
    return np.stack(series + [x]), report


def sensitivity(matrix, zone, reference):
    assert matrix.shape == (4, len(g.STAMP))
    primary = matrix.sum(axis=0)
    alter = {
        k: g.profiles(primary + change * matrix[-1], zone, *reference)
        for k, change in zip(OPTIONS, (0.0, -1.0, 1.0), strict=True)
    }
    for v in alter.values():
        assert sorted(v) == sorted(alter[OPTIONS[0]])
        assert all(v[d][2:] == alter[OPTIONS[0]][d][2:] for d in v)
    return alter


def verify():
    path = Path("provisional.sha256")
    for line in path.read_text().splitlines():
        h, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == h
    assert dto.read(Path("filter.json")) == json.loads(json.dumps(g.tests()))
    return a.sha(path)


def main():
    identity = verify()
    assert not Path("sensitivity.json").exists()
    reference = g.daily_controls()
    data, record = channel_stack()
    results = {}
    saved = {}
    print("Dutch Slough", record, flush=True)
    for mode, index in (("clean", 1), ("with_estimates", 0)):
        results[mode] = {}
        for name, zone in a.CLOCKS.items():
            alt = sensitivity(data[:, index], zone, reference)
            summary = {k: g.windows(v) for k, v in alt.items()}
            results[mode][name] = summary
            for key, item in alt.items():
                # Public evidence retains signed errors only, on matched dates.
                values = np.asarray(list(item.values())).reshape(-1, len(g.COMPARISONS))
                saved[f"{mode}_{name}_{key}"] = values[:, 1:] - values[:, 0:1]
                rows = summary[key]["windows"][1]["all"]
                models = rows.get("panels", {}).get("all", {}).get("estimates", {})
                print(
                    mode,
                    name,
                    key,
                    rows["n"],
                    {k: round(v["rmse_m3s"], 2) for k, v in models.items()},
                    flush=True,
                )
    dest = Path("four-errors.npz")
    np.savez_compressed(dest, **saved)
    a.store(
        "sensitivity",
        {
            "identity": identity,
            "results": results,
            "provisional": record,
            "signed_difference_keys": g.COMPARISONS[1:],
            "error_file": dest.name,
            "error_sha256": a.sha(dest),
        },
    )


if __name__ == "__main__":
    main()
