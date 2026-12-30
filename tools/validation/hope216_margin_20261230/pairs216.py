"""Declare track choice by within-day opportunities, before any backscatter is read."""

from datetime import datetime
import sys
from sources216 import YEARS, HERE, read, digest, report
from radar216 import source
from water216 import url, key, get
from hydro216 import bracket


def select():
    archive = {}
    eligible = {
        r["item"]: r
        for r in read(HERE / "stage.json")["rows"]
        if r["item"] != "field"
        and read(HERE / "scenes.json")["scenes"][r["item"]]["eligible"]
    }
    items = []
    for year in YEARS:
        subset, archive[year] = source(year)
        items.extend(subset)
    rows = []
    for item in items:
        p = item["properties"]
        orbit = p["sat:relative_orbit"]
        side = p["sat:orbit_state"]
        t = datetime.fromisoformat(p["datetime"])
        assert item["assets"]["vv"]["raster:bands"][0]["nodata"] == -32768
        assert "gamma naught" in item["assets"]["vv"]["description"]
        matches = [
            k
            for k, r in eligible.items()
            if abs((datetime.fromisoformat(r["when"]) - t).total_seconds()) <= 86400
        ]
        assert len(matches) <= 1
        rows.append((item, t, orbit, side, matches[0] if matches else None))
    candidates = {}
    chosen = []
    for state in ("ascending", "descending"):
        options = {
            k: sum(m is not None for _, _, o, _, m in rows if o == k)
            for _, _, k, j, _ in rows
            if j == state
        }
        # Maximise coincidences. On ties choose the lower path number.
        best = min(options, key=lambda k: (-options[k], k))
        candidates[state] = dict(matches=options, chosen=best)
        chosen.append(best)
    final = [r for r in rows if r[2] in chosen]
    assert len(final) == len(set(key(t) for _, t, _, _, _ in final))
    return archive, eligible, candidates, final


def acquire():
    archive, eligible, candidates, rows = select()
    for feature, t, o, state, other in sorted(rows, key=lambda r: (r[4] is None, r[1])):
        if key(t).exists():
            continue
        try:
            sample = get(t)
            print(t.date(), o, len(sample), flush=True)
        except (OSError, ValueError, AssertionError) as e:
            print(type(e).__name__, getattr(e, "code", None), flush=True)
            if getattr(e, "code", None) == 429:
                return


def run():
    archive, eligible, candidates, rows = select()
    results = {}
    matches = []
    for feature, t, o, state, other in rows:
        packet = dict(
            utc=t.isoformat(),
            track=o,
            state=state,
            source=url(t),
            matched_scene=other,
            eligible=False,
        )
        results[feature["id"]] = packet
        if key(t).exists():
            err = bracket(t, get(t), "00065")
            packet.update(height=err, sha256=digest(key(t)))
            if err["supported"] and other is not None:
                diff = 0.3048 * (err["value"] - eligible[other]["height_ft"]["value"])
                delta = (
                    t - datetime.fromisoformat(eligible[other]["when"])
                ).total_seconds() / 3600.0
                packet.update(
                    stage_delta_m=diff, lag_h=delta, eligible=abs(diff) <= 0.1
                )
                if packet["eligible"]:
                    matches.append([feature["id"], other])
    return dict(tracks=candidates, catalog=archive, matches=matches, receipts=results)


if __name__ == "__main__":
    if "fetch" in sys.argv:
        acquire()
    else:
        result = run()
        print(result["tracks"])
        for k, r in result["receipts"].items():
            if "stage_delta_m" in r:
                print(
                    r["utc"][:10],
                    r["track"],
                    round(r["stage_delta_m"], 3),
                    r["eligible"],
                )
        print("matched", len(result["matches"]))
        report(result, "pairs")
