"""Test two separate upstream discharges on the same first 42 hours at Little Falls."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from math import ceil, isfinite, sqrt
from pathlib import Path
from statistics import fmean, median
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "pompton_20261227"
sys.path.insert(0, str(SOURCE))
from basin_order import check_files
from tributaries import H, PRIOR, analyze, read, valid
from river_trial import KCFS, sample
from intake_rivers import save

BANDS = {"1-24": (0, 24), "25-42": (24, 42), "pooled": (0, 42)}
BASE = ("official", "held", "sum")
EXTENDED = (*BASE, "pine", "change")


def parse(folder, site="01389500", prefix="flow", parts=2):
    files = check_files(folder)
    checks = {k: files[k] for k in files if k.startswith(prefix + "-")}
    identity = set()
    times = set()
    reasons = Counter()
    accepted = []
    for part in range(1, parts + 1):
        name = f"{prefix}-{part}.json"
        url = urlsplit(checks[name]["url"])
        q = parse_qs(url.query)
        assert url.hostname == "api.waterdata.usgs.gov"
        assert q["monitoring_location_id"] == ["USGS-" + site] and q["parameter_code"] == ["00060"]
        first, last = (datetime.fromisoformat(t).timestamp() for t in q["time"][0].split("/"))
        page = read(folder / name)
        assert page["numberReturned"] == len(page["features"]) and not any(x["rel"] == "next" for x in page["links"])
        for item in page["features"]:
            r = item["properties"]
            assert r["monitoring_location_id"] == "USGS-" + site
            assert (r["statistic_id"], r["parameter_code"], r["unit_of_measure"]) == ("00011", "00060", "ft^3/s")
            identity.add(r["time_series_id"])
            t = int(datetime.fromisoformat(r["time"]).timestamp())
            assert first <= t <= last and t not in times
            times.add(t)
            if t % H:
                reasons["sub_hour"] += 1
            elif r["qualifier"] or r["approval_status"] not in {"Approved", "Provisional"}:
                reasons["qualified_or_unknown"] += 1
            elif r["value"] is None or not isfinite(float(r["value"])) or float(r["value"]) < 0:
                reasons["invalid"] += 1
            else:
                reasons[r["approval_status"]] += 1
                modified = ceil(datetime.fromisoformat(r["last_modified"]).timestamp())
                accepted.append([t, float(r["value"]), modified])
    assert len(identity) == 1
    return dict(receipts=checks, series=identity.pop(), summary=dict(reasons),
                columns=["utc_seconds", "cubic_feet_per_second", "modified_utc_ceiling"], measurements=sorted(accepted))


def anchor(measured, start, delay):
    """Require evidence of source availability by issue time, as well as a minimum age."""
    eligible = [t for t, (q, modified) in measured.items()
                if delay * H <= start - t <= 12 * H and modified <= start]
    if eligible:
        t = max(eligible)
        return dict(time=t, held=measured[t][0], modified=measured[t][1])
    return None


def prior(rows, ref, issue):
    """Do not replace a short or faulty newest curve with an older one."""
    if ref.get("reason") not in (None, "short"):
        return None
    made = ref["issued"]
    assert 6 * H <= issue - made <= 36 * H
    data, = [r["kcfs"] for r in rows if r["issued"] == made]
    assert valid(data, made) and data[0][0] <= issue
    if data[-1][0] < issue + 42 * H:
        return None
    return data


def transfer(curves, target, lag):
    """No observation or official target forecast is available to this calculation."""
    pine = sample(curves[0], target - 6 * H)
    pompton = sample(curves[1], target - lag * H)
    if pine is None or pompton is None:
        return None
    return pine, pompton


def changes(pair, ref, held):
    pine, pompton = pair
    delta = pine - ref[0]
    return dict(pine=max(0.0, held + delta), change=max(0.0, held + delta + pompton - ref[1]))


def matched(s, series, measurements, history, delay, lag):
    if "origin" not in s:
        return dict(day=s["day"], missing=s["reason"]), []
    start = s["origin"]
    meta = dict(issue=start, day=s["day"])
    curves = [prior(series[lid], s["inputs"][lid], start) for lid in ("PINN4", "PPPN4")]
    if not all(curves):
        return meta | dict(missing="older inputs"), []
    meta["earlier_issues"] = [s["inputs"][lid]["issued"] for lid in ("PINN4", "PPPN4")]
    official, = [r["kcfs"] for r in series["LTFN4"] if r["issued"] == start]
    targets = [(t, q) for t, q in official if start < t <= start + 42 * H]
    assert valid(official, start)
    if len(targets) != 7:
        return meta | dict(missing="official targets"), []
    if history is None:
        a = anchor(measurements, start, delay)
        obs = {t: q for t, (q, _) in measurements.items()}
    else:
        record, = [r for r in history if r["official_issue"] == start]
        assert record["written"] <= record["published"] <= start
        assert record["measured"] <= record["written"] and start - record["measured"] <= 12 * H
        assert len(record["history"]) == 64
        a = dict(time=record["measured"], held=record["held"], published=record["published"])
        obs = dict(record["pairs"])
    if a is None or any(t not in obs for t, q in targets):
        return meta | dict(missing="readings"), []
    meta.update(a)
    ref = transfer(curves, a["time"], lag)
    meta["change_supported"] = ref is not None
    outcome = []
    for t, q in targets:
        pair = transfer(curves, t, lag)
        if pair is None:
            return meta | dict(missing="departure outside curve"), []
        pred = {"sum": sum(pair), "held": a["held"], "official": KCFS*q}
        if ref is not None:
            pred.update(changes(pair, ref, a["held"]))
        assert all(isfinite(v) and v >= 0 for v in [obs[t], *pred.values()])
        outcome.append(dict(issue=start, target=t, observed=obs[t], predictions=pred))
    return meta, outcome


def rms(values):
    return sqrt(fmean(e*e for e in values))


def stats(rows, methods):
    out = dict(n=len(rows), distinct=len({x["target"] for x in rows}), starts=len({x["issue"] for x in rows}))
    if not rows:
        return out
    starts = defaultdict(dict)
    for m in methods:
        errors = defaultdict(list)
        for x in rows:
            errors[x["issue"]].append(x["predictions"][m] - x["observed"])
        all_errors = sorted(e for es in errors.values() for e in es)
        per_start = []
        for s, es in errors.items():
            starts[s][m] = rms(es)
            per_start.append(starts[s][m])
        n = len(all_errors)
        out[m] = dict(rmse=rms(all_errors), bias=fmean(all_errors), p10=all_errors[ceil(n*.1)-1],
                      p90=all_errors[ceil(n*.9)-1], by_start=[min(per_start), median(per_start), max(per_start)])
    out["wins"] = {m: sum(row[m] < min(row["official"], row["held"]) for row in starts.values()) for m in methods[2:]}
    return out


def judge(groups, method, minimum):
    all_targets = groups["pooled"]
    failures = []
    if all_targets["starts"] < minimum:
        failures.append("coverage")
    if not all_targets["starts"]:
        return dict(passed=False, failures=failures)
    if 2 * all_targets["wins"][method] <= all_targets["starts"]:
        failures.append("start majority")
    for key, g in groups.items():
        factor = 0.95 if key == "pooled" else 1.05
        for c in ("official", "held"):
            if g[method]["rmse"] > factor * g[c]["rmse"] or (factor < 1 and not g[c]["rmse"]):
                failures.append(key + " vs " + c)
    if method == "change" and (not all_targets["pine"]["rmse"]
                                or all_targets["change"]["rmse"] > 0.95 * all_targets["pine"]["rmse"]):
        failures.append("no incremental gain")
    return dict(passed=not failures, failures=failures)


def rounded(x):
    if isinstance(x, float):
        return round(x, 8)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return x


def evaluate(starts, series, readings, history, delay, lag):
    audit, pairs = [], []
    for item in starts:
        meta, rows = matched(item, series, readings, history, delay, lag)
        audit.append(meta)
        pairs.extend(rows)
    records = dict(lag=lag, delay=delay, audit=audit, pairs=pairs)
    for key, methods in (("sum", BASE), ("change", EXTENDED)):
        groups = {}
        for label, (a, b) in BANDS.items():
            selected = [r for r in pairs if a*H < r["target"] - r["issue"] <= b*H and key in r["predictions"]]
            groups[label] = stats(selected, methods)
        records[key] = dict(scores=groups, decision=judge(groups, key, 6 if history else 30))
    return rounded(records)


def calculate():
    data = read(SOURCE / "upstream.json")
    groups = analyze(data)
    assert groups == read(SOURCE / "support.json")
    saved = read(PRIOR / "later-pairs.json")["LTFN4"]
    assert saved["site"] == "01389500"
    records = read(HERE / "flow.json")["measurements"]
    readings = {t: (q * KCFS / 1000, modified) for t, q, modified in records}
    assert len(readings) == len(records)
    result = {}
    for period, group in groups.items():
        history = saved["aligned"] if period == "december" else None
        for lag in (6, 12):
            for delay in ((None,) if history else (6, 2)):
                label = f"{period}-{lag}-{delay or 'snapshot'}"
                result[label] = evaluate(group["starts"], data["archive"][period], readings, history, delay, lag)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    args = p.parse_args()
    if args.folder:
        save(HERE / "flow.json", parse(args.folder))
    out = calculate()
    save(HERE / "comparison.json", out)
    for name, record in out.items():
        print(name, Counter(s.get("missing", "ok") for s in record["audit"]))
        for method, controls in (("sum", BASE), ("change", EXTENDED)):
            block = record[method]
            g = block["scores"]["pooled"]
            print(method, g["starts"], g["n"], [round(g[m]["rmse"], 3) for m in controls if m in g],
                  g.get("wins"), block["decision"]["failures"])
