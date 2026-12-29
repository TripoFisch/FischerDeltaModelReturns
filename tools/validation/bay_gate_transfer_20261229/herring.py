"""Observed-head diagnostic only. Run from this directory with Sturgeon installed."""
import csv
from collections import Counter
from datetime import datetime, timedelta, UTC
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics
import sys

import fdmr_py

STEP = 900
FT = 0.3048
META = {
    "land": ("ba70bb7562cc47fdb24077ace75965ee", "00065", "ft", "2015-06-24"),
    "sea": ("ce53d9b43bd44fb88f52ea926abce751", "00065", "ft", "2017-09-27"),
    "flow": ("95e97094e4694f2eb12f8948f16b5067", "00060", "ft^3/s", "2015-06-24"),
    "filtered": ("50bd1531a57b463e92f52e6b14bd18f5", "00060", "ft^3/s", "2015-06-25")
}


def save(name, data):
    Path(name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def read_ledger(file, ledger):
    receipt = json.loads(Path(ledger).read_text())[file]
    data = (Path("raw") / file).read_bytes()
    assert sha256(data).hexdigest() == receipt["sha256"]
    doc = json.loads(data)
    assert not any(r["rel"] == "next" for r in doc.get("links", []))
    return doc["features"]


def at(t):
    return datetime.fromtimestamp(t, UTC).isoformat()


def fetch_matches():
    info = {x["id"]: x["properties"] for x in read_ledger("usgs.json", "inventory.json")}
    docs = {k: read_ledger(k + ".json", "inputs.json") for k in ("00065", "00060")}
    series = {}
    description = {}
    for name, (ts, param, units, start) in META.items():
        meta = info[ts]
        assert meta["monitoring_location_id"] == "USGS-011058798"
        assert meta["begin"].startswith(start)
        if param == "00060":
            assert meta["web_description"] == ("Filtered" if name == "filtered" else "Discharge")
        rows = series[name] = {}
        for row in docs[param]:
            p = row["properties"]
            if p["time_series_id"] != ts:
                continue
            assert p["monitoring_location_id"] == "USGS-011058798"
            assert p["parameter_code"] == param and p["unit_of_measure"] == units
            d = datetime.fromisoformat(p["time"])
            assert d.utcoffset() == timedelta(0)
            t = int(d.timestamp())
            assert t not in rows and d.year == 2017
            q = float(p["value"])
            assert math.isfinite(q)
            rows[t] = (q, p["approval_status"], p["qualifier"])
        times = sorted(rows)
        description[name] = dict(id=ts, parameter=param, units=units,
                                 description=meta.get("web_description"), begin=meta["begin"],
                                 end=meta["end"], first=at(times[0]), last=at(times[-1]),
                                 n=len(times),
                                 approvals=Counter(x[1] for x in rows.values()),
                                 qualifiers=Counter(str(x[2]) for x in rows.values()),
                                 steps_s=Counter(b-a for a, b in zip(times, times[1:])))
    values = [series[k] for k in ("land", "sea", "flow")]
    paired = sorted(set.intersection(*(set(d) for d in values)))
    quarters = [t for t in paired if t % STEP == 0]
    approved = [t for t in quarters if all(d[t][1] == "Approved" and not d[t][2] for d in values)]
    support = dict(records=description, shared_exact=len(paired),
                   first=at(quarters[0]), last=at(quarters[-1]),
                   quarters=len(quarters), strict=len(approved),
                   missing_quarters=(quarters[-1]-quarters[0])//STEP+1-len(quarters))
    save("support.json", support)
    return [[t] + [x[t][0] for x in values] + [int(t in approved)] for t in quarters]


def unit_flow(land, sea, width, height, cd, flap=False):
    """Positive is seaward. Test the compiled gate against its rectangular law."""
    spec = (0, width*FT, -3.4*FT, height*FT, 1.0, cd, cd, 1.0, 0.0 if flap else 1.0)
    actual = fdmr_py.gate_device_flow(spec, land*FT, sea*FT)
    top, low = max(land, sea), min(land, sea)
    area = width * max(0.0, min(height, top + 3.4)) * FT**2
    drop = max(0.0, top - max(low, -3.4)) * FT
    direction = 1 if land >= sea else (0 if flap else -1)
    manual = cd * area * direction * math.sqrt(2 * 9.81 * drop)
    assert math.isclose(actual, manual, rel_tol=1e-10, abs_tol=1e-10)
    return actual / FT**3


def hydraulics(rows, cd):
    outputs = {k: {} for k in ("sluice", "symmetric", "flaps", "gap", "memory")}
    for t, a, b, _, _ in rows:
        one = unit_flow(a, b, 6, 1, cd)
        both = one + unit_flow(a, b, 6+7/12 + 7+2/12, 5, cd)
        check = one + unit_flow(a, b, 6+7/12 + 7+2/12, 5, cd, flap=True)
        leak = unit_flow(a, b, 6+7/12, 1.25/12, cd) if b > a else 0
        outputs["sluice"][t] = one
        outputs["symmetric"][t] = both
        outputs["flaps"][t] = check
        outputs["gap"][t] = check + leak
        outputs["memory"][t] = 0.5 * (check + outputs["memory"].get(t-STEP, check))
    return outputs


def turns(x):
    return [(t, x[t] > 0) for t in sorted(x)
            if t-STEP in x and x[t-STEP] * x[t] < 0]


def reversals(truth, model):
    obs, sim = turns(truth), turns(model)
    pending = set(sim)
    diffs = []
    for t, direction in obs:
        ok = [(abs(k-t), k) for k, d in pending if d == direction and abs(k-t) <= STEP]
        if ok:
            _, pick = min(ok)
            diffs.append((pick-t)//60)
            pending.remove((pick, direction))
    return dict(observed=len(obs), predicted=len(sim), hits=len(diffs),
                missed=len(obs)-len(diffs), extra=len(pending), matched_minutes=diffs)


def sign(x):
    return int(x > 0) - int(x < 0)


def score(truth, model):
    keys = sorted(truth.keys() & model.keys())
    if not keys:
        return {"n": 0}
    obs, sim = ({k: m[k] for k in keys} for m in [truth, model])
    err = [sim[t]-obs[t] for t in keys]
    volumes = {}
    for label, vals in [("measured", obs), ("estimated", sim)]:
        volumes[label] = dict(net=sum(vals.values()) * STEP,
                              ebb=sum(max(v, 0) for v in vals.values()) * STEP,
                              flood=sum(max(-v, 0) for v in vals.values()) * STEP)
    v_error = abs(volumes["estimated"]["net"] - volumes["measured"]["net"])
    result = dict(n=len(keys), mae=statistics.mean(map(abs, err)),
                  rmse=math.sqrt(statistics.mean(e*e for e in err)),
                  signs=sum(sign(obs[k]) == sign(sim[k]) for k in keys),
                  volumes_ft3=volumes, absolute_net_error_ft3=v_error,
                  turns=reversals(obs, sim))
    for label, s in [("ebb", 1), ("flood", -1)]:
        part = [sim[t]-obs[t] for t in keys if sign(obs[t]) == s]
        result[label] = dict(n=len(part), bias=statistics.mean(part) if part else None,
                             mae=statistics.mean(map(abs, part)) if part else None)
    return result


def compare(rows):
    assert len(rows) >= 48 and {1, -1} <= {sign(r[3]) for r in rows}
    truth = {t: q for t, _, _, q, _ in rows}
    strict = {t: q for t, _, _, q, good in rows if good}
    models = hydraulics(rows, .60)
    full = {key: score(truth, model) for key, model in models.items()}
    full_controls = [full[k] for k in ("sluice", "symmetric")]
    selected = all(full["flaps"]["mae"] < c["mae"] and
                   full["flaps"]["absolute_net_error_ft3"] < c["absolute_net_error_ft3"]
                   and full["flaps"]["signs"] >= c["signs"] for c in full_controls)
    pairs = {t: truth[t-STEP] for t in truth if t-STEP in truth}
    pairs_truth = {t: truth[t] for t in pairs}
    cases = {
        "approved_unqualified": {k: score(strict, m) for k, m in models.items()},
        "previous_reading": {"hold": score(truth, pairs),
                             **{k: score(pairs_truth, m) for k, m in models.items()}}
    }
    for day in sorted({at(t)[:10] for t in truth}):
        segment = {t: truth[t] for t in truth if at(t)[:10] == day}
        cases[day] = {k: score(segment, m) for k, m in models.items()}
    for cd in (.45, .75):
        cases[f"cd{cd}"] = {k: score(truth, m) for k, m in hydraulics(rows, cd).items()}
    # Keep shared support for both clock perturbations and the aligned run.
    center = {t: q for t, q in truth.items() if t-STEP in truth and t+STEP in truth}
    for offset in (-1, 0, 1):
        cases[f"heads_offset_{15*offset}min"] = {
            k: score(center, {t: m[t+offset*STEP] for t in center}) for k, m in models.items()}
    save("scores.json", dict(nominal=full, followup=selected, sensitivity=cases))
    print("flaps pass diagnostic screen", selected)
    for name, s in full.items():
        print(name, s["n"], round(s["mae"], 3), round(s["rmse"], 3),
              s["signs"], round(s["absolute_net_error_ft3"]), s["turns"])


if __name__ == "__main__":
    if "--parse" in sys.argv:
        matched = fetch_matches()
        with open("matched.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["utc", "land_ft", "sea_ft", "flow_cfs", "approved_unqualified"])
            for t, *other in matched:
                w.writerow([at(t), *other])
    with open("matched.csv", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        compare([[int(datetime.fromisoformat(t).timestamp()), float(a), float(b), float(q), int(good)]
                 for t, a, b, q, good in reader])
