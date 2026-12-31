"""Leave one measurement time out of a diagnostic copy only."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
from math import fsum, sqrt
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"forecast_evidence_20261231"))
import score  # noqa: E402

END = 1798675200


def examine(samples, bands):
    by_time, by_day = Counter(), Counter()
    for s in samples:
        by_time[s.t] += s.error**2
        by_day[s.t//86400] += s.error**2
    peak = min(by_time, key=lambda t: (-by_time[t], t))
    sse = fsum(s.error**2 for s in samples)
    kept = [s for s in samples if s.t != peak]
    n = len(samples)
    before = [sum(abs(s.error) <= band for s in samples) for band in bands]
    after = [sum(abs(s.error) <= band for s in kept) for band in bands]
    return dict(pairs=n, distinct=len(by_time), original=sqrt(sse/n),
                meanAbsolute=fsum(abs(s.error) for s in samples)/n,
                time=datetime.fromtimestamp(peak, timezone.utc).isoformat(),
                timeShare=(by_time[peak]/sse if sse else 0),
                dayShare=(max(by_day.values())/sse if sse else 0),
                repeat=n-len(kept), hits=before,
                hitRate=[v/n for v in before],
                changeRate=[a/len(kept)-b/n for a, b in zip(after, before)] if kept else None,
                diagnostic=sqrt(fsum(s.error**2 for s in kept)/len(kept)) if kept else None)


def inspect(region, inventory, offers):
    reference = score.tabulate(inventory, offers, END)
    _, candidates = score.unique_checks(inventory, offers)
    grouped = defaultdict(lambda: defaultdict(list))
    for key, offer in candidates:
        if offer.samples:
            complete = (offer.pub + 14*score.DAY <= END and len({s.day for s in offer.samples}) == 14)
            grouped[key.parameter, key.role, complete][key].extend(offer.samples)
    measures = []
    for row in reference["measures"]:
        group = grouped[row["parameter"], row["role"], row["complete"]]
        canonical = {(s["source"], s["id"]): s for s in row["total"]["sites"]}
        assert len(canonical) == len(group)
        data = []
        for key, samples in sorted(group.items()):
            station = canonical[key.source, key.id]
            stats = examine(samples, row["thresholds"])
            assert (stats["original"], stats["hits"], stats["pairs"], stats["distinct"]) == (
                station["error"], station["hits"], station["pairs"], station["targets"])
            data.append(dict(stats, station=key.id, source=key.source, name=key.name))
        baseline = median(s["original"] for s in data)
        assert baseline == row["total"]["error"]
        for item in data:
            if item["distinct"] >= 24:
                revised = median(s["diagnostic"] if s is item else s["original"] for s in data)
                item["regionalDiagnostic"] = revised
                item["regionalMove"] = (revised/baseline - 1 if baseline else None)
        accepted = [s for s in data if "regionalMove" in s]
        measures.append(dict(region=region, quantity=row["parameter"], unit=row["unit"],
                             role=row["role"], bands=row["thresholds"], complete=row["complete"],
                             median=baseline, eligible=len(accepted), short=len(data)-len(accepted),
                             majority=sum(s["timeShare"] > .5 for s in accepted),
                             largestMove=max((abs(s["regionalMove"] or 0) for s in accepted), default=None),
                             sites=data))
    return measures


def run(store, regions):
    start = END - 30*score.DAY
    result = []
    for region in score.REGIONS:
        inventory, audit = set(), Counter()
        offers = list(score.entries(store, region, start, END, inventory, audit))
        if region == score.BAY:
            offers.extend(score.issued_bay_tides(store, start, END, inventory, audit))
        offers.extend(score.tidal(store, regions/region, start, END, inventory, audit))
        result.extend(inspect(region, inventory, offers))
    return dict(cutoff=END, regions=list(score.REGIONS), measures=result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("regions", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    evidence = run(args.store, args.regions)
    with args.output.open("x") as f:
        json.dump(evidence, f, indent=2, allow_nan=False)
        f.write("\n")
