"""Compare forecasts at common publication-relative target times and sites."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

from prior import DAY, END, FIELDS, check, save
from reality import forecasts, pairs, prepare


BASE = ("sturgeon", "dsm2")
FILED = ("filed_hold", "filed_tide", "filed_residual")
HISTORIES = ("nominal", "merged", "store", "capture")


def inputs(row, requested, filed):
    models = dict(row["models"])
    if filed and not all(name in models for name in FILED):
        return {}
    supported = {key:models[key] for key in BASE+(FILED if filed else ())}
    for source in requested:
        if row[source] is None:
            return {}
        for key in FIELDS:
            if len(requested) > 1 and key != "weighted":
                continue
            name = source+"_"+key if len(requested) > 1 else key
            supported[name] = row[source]["pred"][key]
    return supported


def station_arrays(records, requested, filed):
    site = defaultdict(list)
    methods = None
    for row, evidence in records:
        pred = inputs(row, requested, filed)
        if not pred:
            continue
        methods = list(pred)
        ii = evidence["indices"]
        value = evidence["values"]
        error = np.column_stack([np.asarray(x)[ii] - value for x in pred.values()])
        check(np.isfinite(error).all(), "nonfinite error")
        block = np.column_stack([np.full(len(ii), row["pub"]), evidence["times"], evidence["day"],
                                 evidence["shift"], ii, error*error])
        site[row["station"]].append(block)
    return methods, {name:np.vstack(series) for name, series in site.items()}


def unique(a):
    if not len(a):
        return a
    check((np.diff(a[:, 0]) >= 0).all(), "publication sort")
    return a[np.unique(a[:, 1], return_index=True)[1]]


def retained(a, mode):
    if mode == "pooled":
        return a
    if mode == "first":
        return a[a[:, 0] == a[0, 0]]
    if mode == "day14":
        return unique(a[a[:, 2] == 14])
    if mode == "unique":
        return unique(a)
    left, right = {"early":(28, 18), "middle":(18, 9), "late":(9, 0)}[mode]
    return unique(a[(END-left*DAY <= a[:, 1]) & (a[:, 1] < END-right*DAY)])


def summary(methods, sites, mode, include_rows):
    audit = dict(n=0, support={}, suppressed={}, stations=0)
    errors = {}
    for site, values in sorted(sites.items()):
        subset = retained(values, mode)
        if len(subset) < 24:
            audit["suppressed"][site] = len(subset)
            continue
        errors[site] = np.sqrt(np.mean(subset[:, 5:], axis=0))
        audit["support"][site] = len(subset)
        audit["n"] += len(subset)
    if not errors:
        return audit
    matrix = np.vstack(list(errors.values()))
    audit.update(stations=len(errors), median=np.round(np.median(matrix, axis=0), 5).tolist())
    if include_rows:
        audit["rmse"] = {site:np.round(x, 5).tolist() for site, x in errors.items()}
    compare = audit["versus"] = {}
    for key in ("sturgeon", "dsm2", "filed_hold", "hold", "merged_weighted", "store_weighted"):
        if key not in methods:
            continue
        change = matrix[:, methods.index(key), None]-matrix
        compare[key] = dict(reduction=np.round(np.median(change, axis=0), 5).tolist(),
                            wins=(change > 1.e-9).sum(0).tolist(),
                            ties=(abs(change) <= 1.e-9).sum(0).tolist())
    return audit


def cohort(records, requested=(), filed=False, full=False):
    methods, sites = station_arrays(records, requested, filed)
    result = dict(methods=methods or [], issues=sum(len(np.unique(a[:, 0])) for a in sites.values()))
    if not methods:
        return result
    for mode in (("unique", "pooled", "first", "day14", "early", "middle", "late") if full
                 else ("unique",)):
        result[mode] = summary(methods, sites, mode, mode == "unique")
    return result


def score(issued, library, exact, full):
    report = {}
    rows = pairs(issued, library, exact, report)
    report["both"] = cohort(rows, full=full)
    report["nominal"] = cohort(rows, ("nominal",), full=full)
    report["nominal_filed"] = cohort(rows, ("nominal",), filed=True)
    for history in HISTORIES[1:]:
        report[history] = cohort(rows, (history,), full=full and history == "merged")
    report["common"] = cohort(rows, HISTORIES)
    report["filed"] = cohort(rows, filed=True)
    return report


def main(data, dest, path):
    report = {}
    issued = forecasts(dest, report)
    truth = prepare(path, data, issued, report)
    for name, library in truth.items():
        report[name] = score(issued, library, False, name == "store")
        if name == "store":
            report["exact"] = score(issued, library, True, False)
    return report


if __name__ == "__main__":
    base, destination, ledger = map(Path, sys.argv[1:4])
    results = main(base, destination, ledger)
    save(destination/"scores.json", results)
    print(results["verification"], results["store"]["matching"])
