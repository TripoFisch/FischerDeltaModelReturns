"""Four independent quarter-hour discharge channels as a retrospective outflow proxy."""

import json
import os
import sys
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import account as a
import numpy as np

import dto

CASES = ("11455420", "11337080", "11337190", "11313433")
NAMES = (
    "Sacramento River at Rio Vista",
    "Threemile Slough near Rio Vista",
    "San Joaquin River at Jersey Point",
    "Dutch Slough below Jersey Island Road",
)
assert a.START == date(2024, 1, 1) and a.STOP == date(2024, 9, 17)
FROM = a.midnight(a.START, UTC)
UNTIL = a.midnight(a.STOP, UTC)
STAMP = np.arange(FROM, UNTIL, 900, dtype=np.int64)
MONTHS = ("01-01", "02-15", "03-31", "05-15", "06-29", "08-13")
REACH = Path(os.environ["ROOT"]) / "tools/validation/bay_reaches_20261229"
ST = Path(os.environ["ST"]) / "research"


def kernel():
    weights = np.ones(1)
    for n in (96, 96, 100):
        weights = np.convolve(weights, np.ones(n) / n)
    assert len(weights) == 290 and np.all(weights > 0.0)
    return weights


def response(signal):
    w = kernel()
    f = np.isfinite(signal)
    y = np.convolve(np.where(f, signal, 0.0), w, mode="valid")
    holes = np.convolve((~f).astype(int), np.ones(len(w), dtype=int), mode="valid")
    y[holes != 0] = np.nan
    return y


def tests():
    w = kernel()
    np.testing.assert_allclose(w, w[::-1], atol=1.0e-15, rtol=0.0)
    np.testing.assert_allclose(response(np.ones(700)), 1.0, rtol=0.0, atol=1.0e-14)
    t = np.arange(len(w)) * 900
    lag = float(t @ w)
    assert abs(lag - 130050.0) < 1.0e-8
    rows = {}
    impulse = np.zeros(720)
    impulse[350] = 1.0
    out = response(impulse)
    np.testing.assert_allclose(out[350 - len(w) + 1 : 351], w[::-1], atol=1.0e-15)
    impulse[350] = np.nan
    assert np.isnan(response(impulse)).sum() == len(w)
    for period in (12.0, 12.4206, 23.9345, 24.0, 24.8412, 25.0, 168.0, 336.0):
        gain = abs(w @ np.exp(2j * np.pi * t / (period * 3600)))
        if period <= 25.0:
            assert gain < 0.001
        rows[str(period)] = gain
    return {
        "length": len(w),
        "mass": w.sum(),
        "delay_s": lag,
        "envelope_response_by_period_h": rows,
        "impulse_ok": True,
        "one_missing_suppresses": len(w),
    }


def receipts():
    doc = REACH / "discharge-archive-2024.json"
    j = dto.read(doc)
    result = {}
    for key, standard in zip(CASES, NAMES, strict=True):
        metadata = j[key]
        assert metadata["name"] == standard
        entries = metadata["sources"]
        assert len(entries) == 6
        records = {}
        for suffix, row in zip(MONTHS, entries, strict=True):
            name = f"{key}_2024-{suffix}.json"
            assert row["file"] == name
            endpoint = urlsplit(row["url"])
            assert endpoint.netloc == "api.waterdata.usgs.gov"
            args = parse_qs(endpoint.query)
            assert args["monitoring_location_id"] == ["USGS-" + key] and args[
                "parameter_code"
            ] == ["00060"]
            begin, end = map(datetime.fromisoformat, args["datetime"][0].split("/"))
            assert FROM <= begin.timestamp() < end.timestamp() <= UNTIL
            path = a.FLOW / name
            assert a.sha(path) == row["sha256"]
            records[name] = row
        result[key] = records
    return {"receipt_sha256": a.sha(doc), "sites": result}


def station(key, metadata):
    series = {}
    flags = Counter()
    approvals = Counter()
    missing = Counter()
    modified = []
    conflicts = set()
    duplicates = 0
    for name, rec in metadata.items():
        data = dto.read(a.FLOW / name)
        assert data["type"] == "FeatureCollection" and rec["rows"] == len(
            data["features"]
        )
        for row in data["features"]:
            p = row["properties"]
            assert p["monitoring_location_id"] == "USGS-" + key
            assert p["parameter_code"] == "00060" and p["statistic_id"] == "00011"
            assert p["unit_of_measure"] == "ft^3/s"
            moment = datetime.fromisoformat(p["time"])
            assert moment.utcoffset() == timedelta()
            ts = int(moment.timestamp())
            assert ts % 900 == 0 and moment.timestamp() == ts
            if not FROM <= ts < UNTIL:
                missing["outside support"] += 1
                continue
            mark = p["qualifier"]
            flags[str(mark)] += 1
            approvals[str(p["approval_status"])] += 1
            if p.get("last_modified"):
                edit = datetime.fromisoformat(p["last_modified"])
                assert edit.utcoffset() == timedelta()
                modified.append((edit.timestamp() - ts) / 86400.0)
            try:
                value = float(p["value"]) * a.CFS
            except (ValueError, TypeError):
                value = np.nan
            if p["approval_status"] != "Approved" or not np.isfinite(value):
                missing["not approved or missing"] += 1
                continue
            x = (value, mark in (None, "", [], ()))
            if ts in series:
                if series[ts] != x:
                    conflicts.add(ts)
                else:
                    duplicates += 1
            series[ts] = x
    for ts in conflicts:
        series.pop(ts, None)
    v = np.array([series.get(int(t), (np.nan, False)) for t in STAMP])
    data = np.stack([v[:, 0], np.where(v[:, 1], v[:, 0], np.nan)])
    summary = {
        "qualifiers": dict(flags),
        "approval": dict(approvals),
        "omissions": dict(missing),
        "duplicates": duplicates,
        "conflicts": len(conflicts),
        "retained": np.isfinite(data).sum(axis=1).tolist(),
        "modified_minus_observed_days": np.quantile(modified, [0, 0.5, 1]).tolist()
        if modified
        else None,
        "mean_m3s": np.nanmean(data[0]),
        "negative": int(np.sum(data[0] < 0)),
    }
    return data, summary


def profiles(series, zone, dayflow, dto_values):
    assert series.shape == STAMP.shape
    filt = response(series)
    centres = STAMP[: len(filt)] + 130050
    assert (centres[0] - FROM) % 900 == 450
    records = {}
    for day in a.day_range(a.START, a.STOP):
        first = a.midnight(day, zone)
        last = a.midnight(day + a.DAY, zone)
        idx = (STAMP >= first) & (STAMP < last)
        j = (centres >= first) & (centres < last)
        count = (last - first) // 900
        if count != j.sum() or count != idx.sum():
            continue
        if not (np.isfinite(filt[j]).all() and np.isfinite(series[idx]).all()):
            continue
        if day not in dayflow or not all(
            day + offset * a.DAY in dto_values for offset in (-1, 0, 1)
        ):
            continue
        assert centres[j][-1] + 130050 - last == 129600
        records[day] = [
            filt[j].mean(),
            series[idx].mean(),
            dayflow[day],
            dto_values[day],
            dto_values[day - a.DAY],
            dto_values[day + a.DAY],
        ]
    return records


def daily_controls():
    # Read only DTO for 2024 and DWR water year 2024, then trim by date before scoring.
    receipt = dto.read(Path("dto-requests.json"))["2024"]
    path = dto.LAB / "dto-2024.json"
    assert a.sha(path) == receipt["sha256"]
    direct = {}
    for r in dto.read(path):
        assert r["stationId"] == "DTO" and r["SENSOR_NUM"] == 23 and r["units"] == "CFS"
        key = date.fromisoformat(dto.cdec.day(dto.cdec.to_utc(r["date"])))
        if not a.START <= key < a.STOP:
            continue
        assert key not in direct and not r["dataFlag"].strip()
        assert r["value"] not in dto.cdec.MISSING
        direct[key] = r["value"] * a.CFS
    data = dto.BANK / "dayflow-api/wy2024.json"
    assert a.sha(data) == dto.read(dto.SHOAL / "dayflow-api.json")["2024"]["sha256"]
    revised = {}
    for r in dto.read(data)["result"]["records"]:
        x = r["Date"].strip()
        key = (
            date.fromisoformat(x)
            if "-" in x
            else datetime.strptime(x, "%m/%d/%Y").date()
        )
        if not a.START <= key < a.STOP:
            continue
        assert key not in revised
        revised[key] = float(r["OUT"].replace(",", "")) * a.CFS
    assert sorted(direct) == sorted(revised) == a.day_range(a.START, a.STOP)
    return revised, direct


COMPARISONS = ("filtered", "unfiltered", "Dayflow", "DTO", "DTO_previous", "DTO_next")


def verdict(rows):
    if not len(rows):
        return {"n": 0}
    v = rows[:, 0]
    cut = np.quantile(v, [0.25, 0.75])
    labels = {
        "all": np.ones(len(v), dtype=bool),
        "low": v <= cut[0],
        "high": v >= cut[-1],
    }
    records = {}
    for name, mask in labels.items():
        ref = v[mask]
        models = {
            k: dto.metrics(rows[mask, j], ref, len(ref))
            for j, k in enumerate(COMPARISONS[1:], start=1)
        }
        loss = abs(rows[mask, 3] - ref) - abs(rows[mask, 2] - ref)
        decisions = {
            "Dayflow_wins": int(np.sum(loss > 0)),
            "DTO_wins": int(np.sum(loss < 0)),
            "ties": int(np.sum(loss == 0)),
            "mean_dayflow_margin_m3s": float(loss[loss > 0].mean())
            if np.any(loss > 0)
            else None,
            "mean_dto_margin_m3s": float(-loss[loss < 0].mean())
            if np.any(loss < 0)
            else None,
        }
        records[name] = {"estimates": models, "paired": decisions}
    return {"n": len(rows), "cutoffs_m3s": cut.tolist(), "panels": records}


def windows(days):
    dates = sorted(days)
    metrics = {}
    for k in (1, 7, 14):
        common = [
            i
            for i in range(len(dates) - k + 1)
            if dates[i + k - 1] - dates[i] == (k - 1) * a.DAY
        ]
        previous = -k
        sparse = []
        for i in common:
            if i >= previous + k:
                sparse.append(i)
                previous = i
        metrics[k] = {}
        for tag, indices in (("all", common), ("disjoint", sparse)):
            rows = np.array(
                [
                    np.mean([days[dates[i] + u * a.DAY] for u in range(k)], axis=0)
                    for i in indices
                ]
            )
            metrics[k][tag] = verdict(rows)
    masks = metrics[1]["all"]
    grades = {}
    for method in ("Dayflow", "DTO"):
        grades[method] = bool(
            masks["n"] >= 60
            and all(p["estimates"][method]["passes"] for p in masks["panels"].values())
        )
    return {"dates": [str(d) for d in dates], "windows": metrics, "passes": grades}


def main():
    controls = daily_controls()
    archive = receipts()
    q = {}
    data = {}
    for site, entry in archive["sites"].items():
        x, s = station(site, entry)
        q[site] = s
        data[site] = x
        print(site, s["retained"], s["qualifiers"], flush=True)
    combined = np.stack([data[k] for k in CASES]).sum(axis=0)
    result = {}
    saved = {}
    for idx, label in enumerate(("approved", "clean")):
        result[label] = {}
        for name, zone in a.CLOCKS.items():
            dictionary = profiles(combined[idx], zone, *controls)
            stats = windows(dictionary)
            result[label][name] = stats
            saved[f"{label}_{name}"] = np.array(list(dictionary.values()))
            body = stats["windows"][1]["all"]
            primary = body.get("panels", {}).get("all", {}).get("estimates", {})
            print(
                label,
                name,
                body["n"],
                stats["passes"],
                {k: round(v["rmse_m3s"], 2) for k, v in primary.items()},
                flush=True,
            )
    dest = ST / "four-water.npz"
    np.savez_compressed(dest, **saved)
    a.store("four-receipts", archive)
    a.store(
        "four-water",
        {
            "identity": a.sha(Path("gauges.sha256")),
            "sources_sha256": a.sha(Path("four-receipts.json")),
            "fields": COMPARISONS,
            "input": q,
            "results": result,
            "scratch_sha256": a.sha(dest),
        },
    )


if __name__ == "__main__":
    for line in Path("gauges.sha256").read_text().splitlines():
        h, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == h
    if sys.argv[1] == "check":
        a.store("filter", tests())
        print(tests())
    elif sys.argv[1] == "score":
        assert not Path("four-water.json").exists()
        assert dto.read(Path("filter.json")) == json.loads(json.dumps(tests()))
        main()
    else:
        raise ValueError("choose check or score")
