"""Daily scores from the production contest matcher, read-only and offline."""

from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
import math
import numpy as np
from pathlib import Path
from unittest.mock import patch

from fdmr_runner import contest, tidal_scores

DAY = 86400
END = int(datetime(2026, 12, 27, 6, tzinfo=timezone.utc).timestamp())
START = END - 30 * DAY
REGIONS = ("sf-bay-delta", "columbia", "puget-sound", "ny-harbor", "rhine-meuse",
           "bosporus", "mississippi-atchafalaya", "humboldt-bay", "venice-lagoon")


def day_number(elapsed):
    return (elapsed - 1) // DAY + 1


def record(rows, key, issued, published, target, observed, estimate, value, other=None):
    day = day_number(target - published)
    if not 1 <= day <= 14:
        return
    assert published < observed <= END and START <= target <= END
    error = estimate - value
    assert math.isfinite(error)
    rows[day, *key].append((issued, observed, error, None if other is None else other - value, published))


def collect(rows, region, matches):
    """Consume the exact prospective keys, already filtered by the contest."""
    bay = region == "sf-bay-delta"
    for (issue, target, location, observed), a in matches.get("live:ours" if bay else "live", {}).items():
        if a is None:
            continue
        reach, source, site, parameter, field, relation, unit = location
        # ISPRA discharge here is reconstructed from rain, never a measured flow.
        if source == "ispra" and parameter == "discharge":
            continue
        if bay and a.cycle.made.get("version") != "ours":
            continue
        key = (reach, source, site, parameter, field, unit)
        args = issue, a.cycle.published, target, observed, a.model, a.observation
        record(rows, ("model", *key), *args)
        if a.baseline_kind == "captured_before_publication" and a.persistence is not None:
            record(rows, ("hold", *key), *args, a.persistence)
        if bay and reach == "delta":
            b = matches.get("live", {}).get((issue, target, location, observed))
            if b is None or b.cycle.made.get("version") != "dsm2":
                continue
            assert b.observation == a.observation
            record(rows, ("DSM2", *key), issue, max(a.cycle.published, b.cycle.published),
                   target, observed, a.model, a.observation, b.model)


def coastal(rows, store, region_dir):
    """Only prospective tidal targets. Keep boundary and proxy stations identifiable."""
    path = store / ("tidal-scores-" + region_dir.name + ".sqlite")
    if not path.exists():
        return
    with closing(contest._read_only(path)) as db, closing(contest._read_only(store / "fdmr.sqlite")) as obs:
        for g in tidal_scores.gauges_for(region_dir):
            readings = tidal_scores.observations(db, obs, g, START - 3600, END)
            query = """SELECT published, clock, predictions FROM issues
                       WHERE clock >= ? AND clock < ? AND proof != 'recovered'"""
            for published, clock, data in db.execute(query, (START - 14 * DAY, END)):
                pred = dict(json.loads(data).get(g.site, []))
                key = ("model", "tidal", g.source, g.site, g.measure, g.role,
                       "m3/s" if g.measure == "flow" else "cm")
                for t, p, v in tidal_scores.pairs(g, pred, readings, max(clock, published), START, END):
                    record(rows, key, published, published, t, t, p, v)


def full_periods(rows):
    """Select before checking completeness, so a gap cannot pick a later run."""
    blocks = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (day, *key), values in rows.items():
        for v in values:
            issued, _, _, _, published = v
            if START <= issued <= END - 14 * DAY and START <= published <= END - 14 * DAY:
                blocks[tuple(key), issued // DAY][published, issued][day].append(v)
    full = defaultdict(list)
    for (key, _), choices in blocks.items():
        days = choices[min(choices)]
        if len(days) == 14:
            for day, samples in days.items():
                full[day, *key].extend(samples)
    return full


def rmse(seq):
    return math.sqrt(math.fsum(e * e for e in seq) / len(seq))


def summarize(rows, complete=False):
    for key, group in sorted(rows.items(), key=lambda item: str(item[0])):
        cycles, times, errors, other, _ = zip(*group)
        dates = len({t // DAY for t in cycles})
        row = [*key, len(group), len(set(times)), dates, rmse(errors),
               None if key[1] == "model" else rmse(other)]
        if complete:
            by_issue = defaultdict(list)
            for issue, _, err, ref, _ in group:
                by_issue[issue].append((err, ref))
            interval = list(np.percentile(errors, [10, 90])) if dates >= 5 else [None, None]
            scores = []
            for issue, pairs in sorted(by_issue.items()):
                errs, refs = zip(*pairs)
                scores.append([issue, len(errs), rmse(errs), None if refs[0] is None else rmse(refs)])
            assert len(scores) == dates
            row.extend([*interval, scores])
        yield row


def run(store, regions):
    results = {}
    mature = {}
    for region in REGIONS:
        rows = defaultdict(list)
        # Intercept the existing exact-pair comparison in this standalone
        # process. The ordinary report, ledger and production code are untouched.
        def audit(cycles, matches, excluded):
            collect(rows, region, matches)
            return []

        with patch.object(contest, "_variant_comparisons", audit):
            report = contest.build(store / "ledger" / (region + ".sqlite"), store / "fdmr.sqlite", END)
        if (regions / region / "tidal_scores.toml").exists():
            coastal(rows, store, regions / region)
        results[region] = list(summarize(rows))
        mature[region] = list(summarize(full_periods(rows), complete=True))
        print(region, len(results[region]), "rows", len(report["cycles"]), "issued records", flush=True)
    return dict(start=START, end=END, columns="day test reach source site parameter field unit pairs observations dates rmse other".split(),
                regions=results, complete=mature, complete_extra=['p10', 'p90', 'issues'])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("store", "regions", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    result = run(args.store, args.regions)
    with args.output.open("x", encoding="utf8") as out:
        json.dump(result, out, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        out.write("\n")
