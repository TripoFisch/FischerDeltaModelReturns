"""Head-to-head scores for forecasts issued in both halves of the UTC date."""
from collections import defaultdict
from pathlib import Path
import importlib.util

import numpy as np

DAY = 86400
HALF = DAY//2


def complete(rows, start, end):
    """Select before checking support. A later forecast cannot rescue a gap."""
    eligible = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for (day, *key), samples in rows.items():
        for value in samples:
            issue, obs, _, _, publication = value
            if not start <= issue <= publication <= end-14*DAY:
                continue
            if not publication < obs <= end or not 1 <= day <= 14:
                raise ValueError("ineligible measurement or lead")
            eligible[tuple(key), publication//HALF][publication, issue][day].append(value)
    full = defaultdict(list)
    for (key, slot), offers in eligible.items():
        selected = offers[min(offers)]
        if len(selected)==14:
            for day, samples in selected.items():
                full[day, *key].extend(samples)
    return full


def summarize(horizons, rows):
    """Keep signed bands conditional on five calendar dates, not five starts."""
    for key, group in sorted(rows.items(), key=lambda item:str(item[0])):
        by_issue = defaultdict(list)
        times = set()
        dates = set()
        errors = []
        reference = []
        slots = {}
        for issue, observed, e, r, publication in group:
            fixed = slots.setdefault(publication//HALF, (publication,issue))
            if fixed != (publication,issue):
                raise ValueError("two releases in one half day")
            dates.add(publication//DAY)
            times.add(observed)
            errors.append(e)
            reference.append(r)
            by_issue[issue].append((e,r))
        if len(by_issue) != len(slots):
            raise ValueError("one issue reported under multiple release times")
        other = key[1] != "model"
        interval = list(np.percentile(errors, [10,90])) if len(dates)>=5 else [None,None]
        scores = []
        for issued, pairs in sorted(by_issue.items()):
            x, y = zip(*pairs)
            scores.append([issued, len(x), horizons.rmse(x), horizons.rmse(y) if other else None])
        yield [*key, len(group), len(times), len(by_issue), horizons.rmse(errors),
               horizons.rmse(reference) if other else None, *interval, scores]


def loader(root, cutoff):
    spec = importlib.util.spec_from_file_location("horizons", Path(root)/"forecast_horizons"/"score.py")
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    api.END, api.START, api.REGIONS = cutoff, cutoff-30*DAY, ("sf-bay-delta",)
    return api


def annotate(payload, clocks):
    """Expose both start counts and separate calendar dates in the public JSON."""
    from datetime import datetime, timezone

    def utc(t):
        return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    payload["sampling"] = "utc-publication-half-day"
    for card in payload["regions"]["sf-bay-delta"]:
        timelines = [clocks[card["parameter"], site] for site in card["sites"]]
        starts = sorted({utc(t) for times in timelines for t in times})
        card["startsUTC"] = starts
        card["dates"] = sorted({s[:10] for s in starts})
        if not card["complete"]:
            continue
        counts = [len({t//DAY for t in stamps}) for stamps in timelines]
        for d in card["days"]:
            d["minStarts"], d["maxStarts"] = d["minDates"], d["maxDates"]
            if (d["minStarts"], d["maxStarts"]) != (min(map(len,timelines)), max(map(len,timelines))):
                raise ValueError("inconsistent release counts")
            d["minDates"], d["maxDates"] = min(counts), max(counts)
    return payload
