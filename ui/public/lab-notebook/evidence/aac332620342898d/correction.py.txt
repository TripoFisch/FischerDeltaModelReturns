"""Independent April–September Little Falls replay with an exponentially fading initial correction."""
import argparse
from collections import Counter
from math import exp, isclose
from pathlib import Path

from route import BANDS, H, HERE, KCFS, matched, parse, read, rounded, save, stats, transfer
from basin_order import check_files
from tributaries import DAY, curves, select, stamp, valid

PERIODS = {"spring": ("2026-04-01", "2026-07-01"), "summer": ("2026-07-01", "2026-09-30")}
METHODS = ("official", "held", "sum", "change", "fade")


def capture(folder):
    receipt = check_files(folder)["earlier.csv"]
    assert receipt["url"].endswith("ets=2026-09-30T00:00Z&fmt=csv&kind=forecasts&tz=UTC")
    flows = curves(folder / "earlier.csv")
    assert set(flows) == {"PINN4", "PPPN4", "LTFN4"}
    return dict(receipt=receipt, issues=flows, observed=parse(folder, parts=6))


def clocks(period, issues):
    start, stop = [stamp(d + " 00:00") for d in PERIODS[period]]
    for day in range(start, stop, DAY):
        own = [r for r in issues["LTFN4"] if day <= r["issued"] < day + DAY]
        if not own:
            yield dict(day=day, reason="no target issue")
            continue
        first = min(own, key=lambda r: r["issued"])
        c = first["issued"]
        if not first["valid"] or not valid(first["kcfs"], c):
            yield dict(day=day, reason="incomplete target")
            continue
        trial = {site: select(issues[site], c) for site in ("PINN4", "PPPN4")}
        yield dict(day=day, origin=c, inputs=trial)


def correction(incoming, adjustment, age):
    assert age > 0
    return max(0.0, incoming + adjustment*exp(-age/(12*H)))


def decide(groups, parts):
    failures = []
    if groups["pooled"]["starts"] < 30 or min(parts) < 12:
        failures.append("coverage")
    for label, g in groups.items():
        if not g["n"]:
            failures.append(label + " missing")
            continue
        for name in METHODS[:-1]:
            threshold = 0.95 if label == "pooled" else 1.05
            if g["fade"]["rmse"] > threshold * g[name]["rmse"] or (label == "pooled" and not g[name]["rmse"]):
                failures.append(f"{label} vs {name}")
    all_hours = groups["pooled"]
    if all_hours["n"] and 2 * all_hours["wins"]["fade"] <= all_hours["starts"]:
        failures.append("start majority")
    return dict(passed=not failures, failures=failures)


def evaluate(period, issues, readings, delay):
    log = []
    pairs = []
    half = [0, 0]
    a, b = [stamp(d + " 00:00") for d in PERIODS[period]]
    for plan in clocks(period, issues):
        meta, rows = matched(plan, issues, readings, None, delay, 6)
        log.append(meta)
        if not rows:
            continue
        if not meta["change_supported"]:
            meta["missing"] = "no prior reference"
            continue
        assert meta["modified"] <= plan["origin"] and meta["time"] <= plan["origin"] - delay*H
        older = [next(r["kcfs"] for r in issues[site] if r["issued"] == t)
                 for site, t in zip(("PINN4", "PPPN4"), meta["earlier_issues"], strict=True)]
        offset = meta["held"] - sum(transfer(older, meta["time"], 6))
        half[int(plan["day"] >= a + (b-a)/2)] += 1
        for row in rows:
            p = row["predictions"]
            assert isclose(p["change"], max(0, p["sum"] + offset), abs_tol=1e-8)
            p["fade"] = correction(p["sum"], offset, row["target"] - meta["time"])
            pairs.append(row)
    scores = {k: stats([r for r in pairs if lo*H < r["target"]-r["issue"] <= hi*H], METHODS)
              for k, (lo, hi) in BANDS.items()}
    return rounded(dict(half=half, starts=log, scores=scores, pairs=pairs, decision=decide(scores, half)))


def calculate():
    archive = read(HERE / "earlier.json")
    records = archive["observed"]["measurements"]
    readings = {t: (q*KCFS/1000, m) for t, q, m in records}
    assert len(readings) == len(records)
    return {f"{p}-{delay}": evaluate(p, archive["issues"], readings, delay)
            for p in PERIODS for delay in (2, 6)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    args = p.parse_args()
    if args.folder:
        save(HERE / "earlier.json", capture(args.folder))
    out = calculate()
    save(HERE / "correction.json", out)
    for k, item in out.items():
        print(k, item["half"], Counter(x.get("missing", "ok") for x in item["starts"]), item["decision"])
        for label, g in item["scores"].items():
            print(label, g["starts"], g["n"], [round(g[m]["rmse"], 3) for m in METHODS if m in g])
