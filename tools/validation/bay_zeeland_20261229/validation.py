"""Read one reserved pair only after every registered choice is fixed."""

import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import numpy as np
import zeenetwork
from fdmr_adapters import rws
from zeedata import BOUT, CALENDAR, TARGETS, calendar, utc
from zeescore import metrics

from collect import LAB, WINDOWS, sha, stamp
from harness import DUTCH, SITES, diagnose, save
from qualification import STEPS
from trials import compare, retain


def prepare(site, file, season, receipts, location):
    raw = file.read_bytes()
    ticket = receipts[file.name]
    assert (
        ticket["status"] == 200
        and len(raw) == ticket["bytes"]
        and sha(raw) == ticket["sha256"]
    )
    response = json.loads(raw)
    [series] = response["WaarnemingenLijst"]
    loc = series["Locatie"]
    metadata = series["AquoMetadata"]
    assert loc["Code"] == site and metadata["Eenheid"]["Code"] == "cm"
    assert metadata["Hoedanigheid"]["Code"] == "NAP"
    assert loc["Coordinatenstelsel"] == location["Coordinatenstelsel"]
    assert max(abs(loc[k] - location[k]) for k in ("Lat", "Lon")) < 2.0e-4
    checks = {}
    duplicates = 0
    clock = []
    for row in series["MetingenLijst"]:
        raw_time = row["Tijdstip"]
        assert raw_time.endswith("+01:00")
        epoch = int(datetime.fromisoformat(raw_time).timestamp())
        assert (
            utc(epoch) == datetime.fromisoformat(raw_time).astimezone(UTC).isoformat()
        )
        meta = row["WaarnemingMetadata"]
        tag = str(meta.get("Kwaliteitswaardecode", ""))
        value = (row.get("Meetwaarde") or {}).get("Waarde_Numeriek")
        if epoch in checks:
            assert checks[epoch] == (value, tag)
            duplicates += 1
        checks[epoch] = (value, tag)
        clock.append(epoch)
    rows = rws.parse(response, 0.01)
    a, b = map(stamp, WINDOWS[season])
    t = np.array([v.t for v in rows], dtype=np.int64)
    y = np.array([v.value for v in rows])
    good = np.array([checks[int(v.t)][1] == "00" for v in rows], bool)
    assert t.size > 1 and np.isfinite(y).all() and abs(y).max() < 8.0
    assert (
        np.all(np.diff(t) > 0)
        and np.all(t % 600 == 0)
        and t.min() >= a
        and t.max() <= b
    )
    for ts, value in zip(t, y, strict=True):
        assert abs(checks[int(ts)][0] * 0.01 - value) < 1.0e-10
    record = {
        "native_count": len(clock),
        "repeated_identical": duplicates,
        "usable": len(t),
        "qualifiers": dict(Counter(v.qualifier for v in rows)),
        "strict_00": int(good.sum()),
        "largest_internal_gap_s": int(np.diff(t).max()),
        "from": utc(t[0]),
        "to": utc(t[-1]),
        "missing_including_endpoints": (b - a) // 600 + 1 - len(t),
        "raw_unit": "cm NAP",
        "zone": "+01:00",
        "offset_from_development_degrees": {
            k: loc[k] - location[k] for k in ("Lat", "Lon")
        },
    }
    if site == BOUT:
        assert t[0] == a and t[-1] == b and np.diff(t).max() <= 1800, record
        assert np.array_equal(
            t[t <= a + 48 * 3600], np.arange(a, a + 48 * 3600 + 1, 600)
        ), record
    return (t, y, good), record


def load(season):
    receipts = json.loads(Path("reserved.json").read_bytes())
    dev = json.loads((DUTCH / "replay-inputs.json").read_bytes())["measurements"]["pia"]
    series = {}
    info = {}
    for site in SITES:
        name = LAB / "reserved" / f"{season}-{site}.json"
        series[site], info[site] = prepare(
            site, name, season, receipts, dev[site]["positions"]
        )
    return series, info


def pair(period, series, sim, carrier=False):
    _start, score, end = calendar(period)
    t = sim["times"]
    b, sea, normal = series[BOUT]
    summary = {}
    all_times = np.arange(score, end + 1, 600)
    expected = len(all_times)
    shared = np.intersect1d(all_times, b)
    for site in TARGETS:
        f, z, good = series[site]
        shared = np.intersect1d(shared, f)
        clock = np.intersect1d(np.intersect1d(f, b), all_times)
        it = np.searchsorted(t, clock)
        assert np.array_equal(t[it], clock)
        ib = np.searchsorted(b, clock)
        ii = np.searchsorted(f, clock)
        observed = z[ii]
        outside = sea[ib]
        assert np.allclose(outside, sim["sea"][it], rtol=0, atol=1.0e-7)
        prediction = outside if carrier else sim["stages"][site][it]
        strict = good[ii] & normal[ib]
        # Pair only on real exterior and interior readings. No interpolation.
        if not strict.any():
            raise ValueError("no strict 00 target pairs")
        complete = np.ones(len(clock), bool)
        consecutive = (ib > 0) & (clock - b[np.maximum(0, ib - 1)] == 600)
        delta = outside - sea[np.maximum(0, ib - 1)]
        masks = {
            "paired": complete,
            "both_00": strict,
            "rising_exterior": consecutive & (delta > 0),
            "falling_exterior": consecutive & (delta < 0),
            "first_half": clock < score + 7 * 86400,
            "second_half": clock >= score + 7 * 86400,
            "modeled_closed": sim["closed"][it],
            "modeled_open": ~sim["closed"][it],
        }
        scores = {
            k: metrics(clock, observed, prediction, m, k in ("paired", "both_00"))
            for k, m in masks.items()
        }
        # Include both endpoints as in the legacy control. Put the rightmost
        # reading in the final day once, with no overlap.
        day = np.minimum(13, (clock - score) // 86400)
        assert day.min() >= 0
        scores["daily"] = {
            str(i + 1): metrics(clock, observed, prediction, day == i)
            for i in range(14)
        }
        assert sum(x["n"] for x in scores["daily"].values()) == len(clock)
        scores.update(
            coverage=len(clock) / expected,
            strict_coverage=int(strict.sum()) / expected,
            expected_10min=expected,
        )
        summary[site] = scores
    mean = {
        m: float(np.mean([s[m]["rmse"] for s in summary.values()]))
        for m in ("paired", "both_00", "first_half", "second_half")
        if all(s[m]["n"] for s in summary.values())
    }
    out = {
        "mean_rmse": mean,
        "stations": summary,
        "minimum_coverage": min(s["coverage"] for s in summary.values()),
        "minimum_strict_coverage": min(s["strict_coverage"] for s in summary.values()),
        "all_four_native_pairs": len(shared),
    }
    if not carrier:
        out["hydraulics"] = sim["info"]
        if len(shared) >= 0.9 * expected:
            obs = {k: y[np.searchsorted(f, shared)] for k, (f, y, _) in series.items()}
            i = np.searchsorted(t, shared)
            model = {BOUT: sim["sea"][i], **{s: sim["stages"][s][i] for s in TARGETS}}
            out["propagation"] = diagnose(shared, obs, model)
    return out


def frozen():
    manifest = Path("validation.sha256")
    assert manifest.is_file()
    files = set()
    for row in manifest.read_text().splitlines():
        digest, name = row.split("  ", 1)
        assert Path(name).name == name and name not in files
        assert sha(Path(name).read_bytes()) == digest, name
        files.add(name)
    assert {
        "reserved.json",
        "validation.py",
        "selected.json",
        "choice.py",
        "qualification.py",
    } <= files
    assert {p.name for p in Path().glob("*.py")} <= files
    candidate = json.loads(Path("selected.json").read_bytes())["choice"]
    assert candidate and candidate["full_series_pass"]
    return candidate, sha(manifest.read_bytes())


def evaluate(season, series, run):
    measured = {BOUT: series[BOUT]}
    outputs = {}
    for step in STEPS:
        original = zeenetwork.run(season, measured, step, None)
        test = run(season, measured, step)
        retain(f"validation-{season}-{step}-current", original)
        retain(f"validation-{season}-{step}-candidate", test)
        control = pair(season, series, original)
        carrier = pair(season, series, original, carrier=True)
        result = pair(season, series, test)
        checks = compare(result, control, carrier, control)
        checks["strict_support"] = result["minimum_strict_coverage"] >= 0.90
        h = result["hydraulics"]
        checks["other_physics"] = bool(
            h.get("pool_worst_signed_power_w", 0.0) >= -1.0
            and h.get("min_pool_volume_m3", 1.0) >= 0.0
            and h.get("min_channel_average_section_m2", 1.0) > 0.0
            and h.get("min_cell_volume_m3", 1.0) > 0.0
            and h.get("n_steps_negative_cell", 0) == 0
        )
        checks["passes"] = bool(
            checks["passes"] and checks["strict_support"] and checks["other_physics"]
        )
        outputs[str(step)] = {
            "forecast_claim": False,
            "decision": checks,
            "candidate": result,
            "current": control,
            "exterior": carrier,
        }
    return outputs


def main():
    from choice import execute

    chosen, digest = frozen()
    assert not Path("validation-summary.json").exists()
    report = {"frozen_sha256": digest, "candidate": chosen, "periods": {}}
    for tag, (begin, end) in WINDOWS.items():
        start = stamp(begin)
        score = utc(start + 48 * 3600).split("+")[0]
        period = {"calendar": [begin, score, end], "passed": False}
        try:
            series, receipt = load(tag)
            period["support"] = receipt
            with patch.dict(CALENDAR, {tag: (begin, score, end)}):
                result = evaluate(tag, series, execute(chosen))
            save(f"validation-{tag}", result)
            period["passed"] = all(
                item["decision"]["passes"] for item in result.values()
            )
            period["step_means"] = {
                dt: {
                    k: item[k]["mean_rmse"]
                    for k in ("current", "exterior", "candidate")
                }
                for dt, item in result.items()
            }
        except (
            AssertionError,
            ValueError,
            RuntimeError,
            KeyError,
            IndexError,
            OSError,
        ) as e:
            period.update(failure=type(e).__name__, message=str(e)[:400])
        report["periods"][tag] = period
        print(
            tag,
            period.get("step_means"),
            period.get("message"),
            period["passed"],
            flush=True,
        )
    report["all_pass"] = all(p["passed"] for p in report["periods"].values())
    save("validation-summary", report)


if __name__ == "__main__":
    main()
