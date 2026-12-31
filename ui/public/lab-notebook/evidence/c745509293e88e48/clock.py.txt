"""Matched sensor-clock diagnostics on the published verification library."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys

import numpy as np

from prior import DAY, END, KINDS, STOP, check, database, identity, save
from fdmr_runner.ledger import stamp as source_time
from reality import archive, forecasts, pairs
from scores import cohort, inputs, summary


def audit(path, reported):
    receipts = Counter()
    db = database(path)
    try:
        releases, seen = set(), set()
        for cycle, public, made in db.execute(
                "SELECT c.cycle,published,c.made FROM cycles c JOIN publication_receipts "
                "USING(cycle,kind) WHERE kind=? AND published<=?", (KINDS[0], STOP)):
            _, token, release, effective, source = identity(made, cycle)
            check(token and release and effective and source, "incomplete release information")
            releases.add(release)
            seen.add(token)
            effective = source_time(effective)
            run = datetime.strptime(source, '%Y%m%dT%H%MZ').replace(tzinfo=timezone.utc).timestamp()
            receipts["releases"] += 1
            receipts["delta_later_than_nominal"] += int(effective > cycle)
            receipts["run_later_than_nominal"] += int(run > cycle)
            receipts["future_source"] += int(max(effective, run) > public)
        check(not receipts["future_source"], "source after publication")
        receipts["unique_tokens"] = len(seen)
        reported["release_labels"] = sorted(releases)
    finally:
        db.close()
    reported["receipt_summary"] = receipts


def diagnostics(rows, name, original):
    """Rows were gated for full coverage before any timestamp sensitivity."""
    sites = defaultdict(dict)
    methods = None
    for row, paired in rows:
        models = inputs(row, ("nominal",) if name == "nominal" else (), False)
        if not models:
            continue
        methods = list(models)
        values = np.stack([np.array(values) for values in models.values()], axis=1)
        offered = row["targets"]
        retained = sites[row["station"]]
        for i, t, shift, truth in zip(paired["indices"], paired["times"], paired["shift"],
                                      paired["values"]):
            if t in retained:
                continue
            estimate = values[i]
            adj = None
            status = "exact"
            if shift == 0:
                adj = estimate
            elif abs(shift) != 900:
                status = "other"
            else:
                j = i-1 if shift > 0 else i+1
                if not 0 <= j < len(offered):
                    status = "endpoint"
                elif abs(offered[i]-offered[j]) != 3600:
                    status = "coarse"
                else:
                    status = "quarter"
                    check((offered[i]-t)*(offered[j]-t) < 0, "failed bracket")
                    adj = 0.75*estimate+0.25*values[j]
            retained[t] = (row["pub"], status, estimate-truth, None if adj is None else adj-truth)
    results = {"methods":methods}
    totals = results["times"] = Counter()
    rows = results["bias"] = {}
    for site, entries in sorted(sites.items()):
        column = list(entries.values())
        totals.update(r[1] for r in column)
        if len(entries) < 24:
            continue
        error = np.vstack([r[2] for r in column])
        rmse = np.sqrt(np.mean(error*error, axis=0))
        check(np.allclose(rmse, original["unique"]["rmse"][site], rtol=0, atol=.000006),
              "replay differs")
        bias = error.mean(axis=0)
        rows[site] = dict(offset=np.round(bias, 5).tolist(),
                          offset_fraction=np.round((bias/rmse)**2, 6).tolist(),
                          scatter=np.round(np.std(error, axis=0), 5).tolist())
    results["under_one_percent"] = sorted(site for site, values in original["unique"]["rmse"].items()
                                          if abs(values[0]-values[1]) < .01*values[1])
    results["issues_by_window"] = {}
    for key, (left, right) in {"early":(28, 18), "middle":(18, 9), "late":(9, 0)}.items():
        support = [(site, entry[0]) for site, samples in sites.items()
                   for t, entry in samples.items() if END-left*DAY <= t < END-right*DAY]
        results["issues_by_window"][key] = dict(measurements=len(support),
                                                publications=len(set(p for _, p in support)),
                                                station_issues=len(set(support)))
    for mode in ("exact", "quarter", "matched"):
        paired = {"nearest":{}, "aligned":{}}
        for site, entries in sites.items():
            subset = [(int(pub), int(t), int((t-pub-1)//DAY+1), a, b)
                      for t, (pub, status, a, b) in entries.items()
                      if b is not None and (mode == "matched" or mode == status)]
            if not subset:
                continue
            for idx, key in enumerate(paired):
                paired[key][site] = np.array([[p, t, d, 0, 0, *(data[idx]**2)]
                                              for p, t, d, *data in subset])
        item = results[mode] = {k:summary(methods, a, "pooled", True) for k, a in paired.items()}
        grouped = item["changes"] = {}
        for control, trial in ((0, 1), (0, -1), (1, -1), (2, -1)):
            if len(methods) == 2 and trial == -1:
                continue
            def closer(label, site):
                v = item[label]["rmse"][site]
                return v[trial] < v[control]
            grouped[methods[trial]+"_vs_"+methods[control]] = sorted(
                site for site in item["nearest"].get("rmse", {})
                if closer("nearest", site) != closer("aligned", site))
    return results


def main(path, destination):
    report = {}
    issued = forecasts(destination, report)
    audit(path, report)
    report["without_day14"] = sum(1 for r in issued if r["targets"][-1]-r["pub"] <= 13*DAY)
    names = set(r["station"] for r in issued)
    lower = min(r["pub"] for r in issued)
    library = archive(path, names, lower, Counter())
    exact = report["exact"] = {}
    aligned = pairs(issued, library, True, exact)
    exact["both"] = cohort(aligned)
    exact["nominal"] = cohort(aligned, ("nominal",))
    evidence = pairs(issued, library, False, report)
    for label in ("both", "nominal"):
        full = cohort(evidence, ("nominal",) if label == "nominal" else (), full=True)
        report[label] = full
        report[label+"_sensitivity"] = diagnostics(evidence, label, full)
    return report


if __name__ == "__main__":
    file, private = map(Path, sys.argv[1:3])
    results = main(file, private)
    save(private/"clock.json", results)
    print(results["receipt_summary"], results["exact"]["matching"])
