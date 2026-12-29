"""One sealed protocol for fresh scores and separately labeled older partial panels."""

import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_adapters import rws

from protocol import (
    CELLS,
    CHANNEL,
    DATA,
    DUTCH,
    MODULES,
    OTHER,
    SHAPE,
    STORE,
    TEST,
    H,
    crossing,
    digest,
    jobs,
    read,
    verify,
)
from windows import FRESH, REPEAT

MAIN = ("surface", "candidate", "bisected")
FAIL = (
    AssertionError,
    KeyError,
    ValueError,
    RuntimeError,
    IndexError,
    OSError,
    TypeError,
)


def load(key, post):
    donor, source = (
        ((CHANNEL, OTHER) if key == "spring" else (SHAPE, CELLS))
        if post
        else (Path.cwd(), STORE)
    )
    dev = read(DUTCH / "replay-inputs.json")["measurements"]["pia"]
    records = read(donor / "reserved.json")
    inputs = {}
    support = {}
    for site in H.SITES:
        path = source / "lab" / "reserved" / (key + "-" + site + ".json")
        expected = records[path.name]
        assert expected["status"] == 200 and expected["sha256"] == digest(path)
        raw = read(path)
        [obs] = raw["WaarnemingenLijst"]
        rows = obs["MetingenLijst"]
        grades = Counter(
            str(row["WaarnemingMetadata"].get("Kwaliteitswaardecode", ""))
            for row in rows
        )
        support[site] = {
            "n": len(rows),
            "grades": dict(grades),
            "file": path.name,
            "sha256": expected["sha256"],
            "adapter_count": len(rws.parse(raw, 0.01)),
        }
        try:
            series, report = TEST.prepare(
                site, path, key, records, dev[site]["positions"]
            )
            support[site]["data"] = report
            inputs[site] = series
        except FAIL as err:
            support[site].update(failure=type(err).__name__, message=str(err)[:200])
    return inputs, support


def site_support(fields, score, end):
    t, _, quality = fields[DATA.BOUT]
    expected = np.arange(score, end + 1, 600)
    n = len(expected)
    assert n == 2017
    decisions = {}
    for code in DATA.TARGETS:
        if code not in fields:
            decisions[code] = {"expected": n, "usable": False, "no_data": True}
            continue
        a, _, q = fields[code]
        shared = np.intersect1d(np.intersect1d(t, a), expected)
        accepted = quality[np.searchsorted(t, shared)] & q[np.searchsorted(a, shared)]
        count = int(accepted.sum())
        decisions[code] = {
            "expected": n,
            "paired": len(shared),
            "both_00": count,
            "usable": count >= 0.9 * n,
        }
    return decisions


def assess(label, buckets, rows):
    physical = rows[label]["hydraulics"]
    if label == "surface":
        assert physical["dx"] == 200 and physical["cut"] == 3
        ref = rows["current"]["hydraulics"]
        ok = {
            "coverage": min(
                rows[label]["minimum_coverage"], rows[label]["minimum_strict_coverage"]
            )
            >= 0.9,
            "starts": physical["starts"] == ref["starts"]
            and physical["first_closed"] == ref["first_closed"],
            "leak": physical["max_abs_flow_shut_m3s"] < 0.01,
            "pressure": physical["worst_signed_power_w"] >= -1.0,
            "volume": physical["net_storage_fraction_prism"] < 0.001,
        }
        ok["mobile"] = (
            physical["n_steps_negative_cell"] == 0
            and physical["min_cell_volume_m3"] > 0.0
        )
        ok["iteration"] = (
            physical["max_absolute_local_sum_m3"] < 1.0
            and physical["max_device_head_residual_m"] < 1.0e-8
        )
    else:
        ok = crossing.physical(rows[label], rows["current"])
    gains = crossing.compare(buckets, label)
    omit = crossing.block_tests(buckets, label)
    return {
        "physical": ok,
        "gains": gains,
        "passed": all(ok.values()) and crossing.accepted(gains),
        "omissions": omit,
        "robust": all(crossing.accepted(x) for x in omit.values()),
    }


def replay(key, streams, steps, post):
    start, score, end = DATA.calendar(key)
    decisions = site_support(streams, score, end)
    sites = [k for k in DATA.TARGETS if decisions[k]["usable"]]
    outcome = {"sites": sites, "site_checks": decisions, "post_hoc": post, "steps": {}}
    if (not post and len(sites) != 3) or (post and len(sites) < 2):
        outcome["failure"] = "insufficient target support"
        return outcome
    chosen = jobs()
    if post:
        del chosen["bisected"]
    source = {DATA.BOUT: streams[DATA.BOUT]}
    saved = {}
    for dt in steps:
        results = {}
        moments = {}
        for name, call in chosen.items():
            try:
                model = call(key, source, dt)
                MODULES["trials"].retain(f"{key}-{dt}-{name}", model)
                with (
                    patch.object(H, "SITES", [DATA.BOUT, *sites]),
                    patch.object(H, "TARGETS", sites),
                    patch.object(DATA, "TARGETS", sites),
                    patch.object(TEST, "TARGETS", sites),
                ):
                    levels = TEST.pair(key, streams, model)
                    terms = crossing.daily(streams, model, DATA, (start, score, end))
                    if name == "current":
                        results["exterior"] = TEST.pair(
                            key, streams, model, carrier=True
                        )
                        moments["exterior"] = crossing.daily(
                            streams, model, DATA, (start, score, end), True
                        )
                    moments[name] = terms
                    results[name] = levels
                print(
                    key, dt, name, round(levels["mean_rmse"]["paired"], 5), flush=True
                )
            except FAIL as e:
                print(key, dt, name, type(e).__name__, str(e)[:160], flush=True)
                results[name] = {"failure": type(e).__name__, "message": str(e)[:250]}
        filename = f"stages-{key}-{dt}"
        H.save(filename, results)
        summary = {
            "file": filename + ".json",
            "sha256": digest(Path(filename + ".json")),
            "means": {
                name: crossing.rms(u).mean(axis=0).tolist()
                for name, u in moments.items()
            },
        }
        for name, arr in moments.items():
            saved[f"{dt}_{name}"] = arr
        if not post:
            for name in MAIN:
                if {name, "current", "span", "exterior"} <= set(moments):
                    summary[name] = assess(name, moments, results)
            if {"candidate", "bisected"} <= set(moments):
                summary["spatial"] = crossing.stability(
                    moments["candidate"], moments["bisected"]
                )
        outcome["steps"][str(dt)] = summary
    archive = Path(f"moments-{key}.npz")
    np.savez_compressed(archive, **saved)
    outcome.update(moments=archive.name, sha256=digest(archive))
    if not post:
        decisions = {}
        for family, variants in (
            ("surface", ("surface",)),
            ("channels", ("candidate", "bisected")),
        ):
            complete = all(
                f"{dt}_{name}" in saved and name in outcome["steps"][str(dt)]
                for name in variants
                for dt in steps
            )
            item = {"passed": False, "robust": False, "complete": complete}
            if complete:
                tests = [
                    v[name] for v in outcome["steps"].values() for name in variants
                ]
                limits = [x["passed"] for x in tests]
                if family == "channels":
                    limits.extend(
                        v["spatial"]["accepted"] for v in outcome["steps"].values()
                    )
                time = {
                    name: crossing.stability(*[saved[f"{dt}_{name}"] for dt in steps])
                    for name in variants
                }
                limits.extend(c["accepted"] for c in time.values())
                item.update(
                    passed=all(limits),
                    robust=all(t["robust"] for t in tests),
                    timestep=time,
                )
            decisions[family] = item
        outcome["families"] = decisions
    return outcome


def run(key):
    frozen = verify()
    post = key in REPEAT
    assert key in {*FRESH, *REPEAT}
    assert not Path(f"test-{key}.json").exists()
    if post:
        assert all(Path(f"test-{case}.json").is_file() for case in FRESH)
    begin, end = TEST.WINDOWS[key]
    first = DATA.utc(DATA.stamp(begin) + 48 * 3600).split("+")[0]
    dates = (begin, first, end)
    record = {"manifest": frozen, "clock": dates, "period": key, "diagnostic": post}
    try:
        inputs, support = load(key, post)
        record["input"] = support
        assert DATA.BOUT in inputs, "unsupported outside hydrograph"
        with patch.dict(DATA.CALENDAR, {key: dates}):
            result = replay(key, inputs, (300,) if post else (300, 150), post)
        record.update(result)
    except FAIL as err:
        record.update(failure=type(err).__name__, message=str(err)[:260])
    H.save("test-" + key, record)
    print(
        key,
        "diagnostic" if post else "main",
        record.get("families", record.get("failure")),
        flush=True,
    )


if __name__ == "__main__":
    for k in sys.argv[1:]:
        run(k)
