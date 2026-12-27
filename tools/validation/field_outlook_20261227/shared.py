"""Extract the reaches shared by the two published Bay–Delta maps."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast_horizons"))
import score  # noqa: E402
from fdmr_runner import contest  # noqa: E402


def common(cycles, excluded):
    """Check the two publication receipts and reach metadata, once per issue."""
    shared = {}
    for (issue, kind), cycle in cycles.items():
        if kind != "live":
            continue
        ours = cycles.get((issue, "live:ours"))
        if not ours or ours.made.get("version") != "ours":
            excluded["no_variant"] += 1
            continue
        if not all(c.recorded > 0 and c.published and c.recorded <= c.published <= score.END
                   for c in (ours, cycle)):
            excluded["missing_publication"] += 1
            continue
        reaches = {r["id"]: r for r in ours.made["reaches"]}
        for entry in cycle.made["reaches"]:
            name = entry["id"]
            if name == "delta" or entry["kind"] not in ("coastal-field", "2d-field", "river-routing"):
                continue
            if entry != reaches.get(name):
                excluded["different_reach_" + name] += 1
                continue
            shared[issue, name] = max(ours.published, cycle.published), entry
    return shared


def collect(rows, cycles, matches, exclusions):
    shared = common(cycles, exclusions)
    for (issue, target, location, observed), pair in matches.get("live", {}).items():
        reach, source, site, parameter, field, relation, unit = location
        if reach == "delta":
            continue
        if pair is None or (issue, reach) not in shared:
            exclusions["unconfirmed_shared_pairs"] += 1
            continue
        published, entry = shared[issue, reach]
        if min(target, observed) <= published or observed > score.END:
            exclusions["outside_window"] += 1
            continue
        assert not relation
        key = (reach, source, site, parameter, field, unit)
        args = issue, published, target, observed, pair.model, pair.observation
        score.record(rows, ("model", *key), *args)
        if pair.baseline_kind == "captured_before_publication" and pair.persistence is not None:
            score.record(rows, ("hold", *key), *args, pair.persistence)
        # contest removes source values past the native horizon. A river's
        # uncorrected value is an internal control. Only the Bay uses NOAA.
        if pair.source is not None and entry.get("source_fields", {}).get(field):
            if reach == "bay":
                assert entry.get("source_native_through") or entry.get("extension_from")
                score.record(rows, ("NOAA", *key), *args, pair.source)
            elif entry["kind"] == "river-routing" and field == "temperature":
                score.record(rows, ("uncorrected", *key), *args, pair.source)
    return shared


def run(store):
    rows = defaultdict(list)
    excluded = Counter()
    versions = Counter()

    def audit(cycles, matches, _):
        shared = collect(rows, cycles, matches, excluded)
        for issue in {issue for issue, reach in shared}:
            versions[cycles[issue, "live"].version[0]] += 1
        return []

    with patch.object(contest, "_variant_comparisons", audit):
        contest.build(store / "ledger/sf-bay-delta.sqlite", store / "fdmr.sqlite", score.END)
    return dict(start=score.START, end=score.END, exclusions=excluded, issues_by_code=versions,
                regions={"sf-bay-delta": list(score.summarize(rows))},
                complete={"sf-bay-delta": list(score.summarize(score.full_periods(rows), complete=True))})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    data = run(args.store)
    for k in ("regions", "complete"):
        print(k, len(data[k]["sf-bay-delta"]), Counter((x[1], x[5], x[7]) for x in data[k]["sf-bay-delta"]))
    print(data["exclusions"])
    with args.destination.open("x", encoding="utf8") as out:
        json.dump(data, out, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        out.write("\n")
