"""Screen two forecast changes on observation snapshots saved at issuance."""
from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from statistics import median
from unittest.mock import patch
import argparse
import json
import math
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forecast_horizons"))
sys.path.insert(0, str(HERE))
import score  # noqa: E402
from fdmr_runner import contest  # noqa: E402
from shared import common  # noqa: E402

H = 3600
DAY = 24 * H
BANDS = ((1, 1), (2, 5), (6, 10), (11, 14))


def history(db, pair, location):
    reach, source, site, parameter, field, _, unit = location
    query = """SELECT b.point,b.state FROM baseline_snapshots b JOIN points p ON b.point=p.id
               WHERE b.cycle=? AND b.kind='live' AND p.reach=? AND p.source=? AND p.site=?
               AND p.parameter=? AND p.field=? AND p.relation IS NULL"""
    issue = pair.cycle.issue
    records = db.execute(query, (issue, reach, source, site, parameter, field)).fetchall()
    if len(records) != 1:
        return None
    point, text = records[0]
    state = json.loads(text)
    raw = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
    assert sha256(raw).hexdigest() == state["history_sha256"]
    saved = json.loads(raw)
    assert saved["unit"] == unit == state["unit"]
    origin = pair.cycle.origin
    assert origin == state["origin"] and state["captured_at"] == pair.cycle.recorded <= pair.cycle.published
    assert state["persistence"] == pair.persistence
    assert len(saved["rows"]) == state["history_count"]
    rows = []
    for t, v, _, fetched in saved["rows"]:
        assert t <= origin and fetched <= state["captured_at"] and math.isfinite(v)
        if t > origin - DAY:
            rows.append((t, v))
    if not rows:
        return None
    # Get every issued hour, independent of which measurements verified.
    query = """SELECT t,value FROM predictions WHERE cycle=? AND kind='live' AND point=?
               AND t>=? AND t<? ORDER BY t"""
    forecast = dict(db.execute(query, (issue, point, issue, issue + DAY)))
    return rows, forecast, state["history_sha256"]


def thermal(rows, first, issue, target, published, model, held):
    phase = issue + ((target - issue) % DAY)
    if phase not in first:
        return held, model, True
    # Compare time-of-day on the circle so midnight does not leave a gap.
    nearby = [(t, v) for t, v in rows if abs((target - t + DAY // 2) % DAY - DAY // 2) <= H // 2]
    cycle = max(nearby)[1] if nearby else held
    return cycle, model + (cycle - first[phase]) * math.exp(-(target - published) / (48 * H)), not nearby


def flow(rows, origin, target, model, held):
    bins = [[v for t, v in rows if start <= (origin - t) / H < start + 3] for start in (0, 3)]
    if not all(bins):
        return model, True
    slope = (median(bins[0]) - median(bins[1])) / 3
    h = (target - origin) / H
    adjustment = slope * 12 * (1 - math.exp(-h / 12)) * math.exp(-h / 48)
    bound = abs(held) / 2
    return max(0, model + max(-bound, min(bound, adjustment))), False


def screen(path, obs, heat):
    results = {}
    excluded = Counter()
    groups = defaultdict(lambda: defaultdict(list))
    hashes = {}

    def audit(cycles, matches, _):
        shared = common(cycles, excluded) if heat else {}
        cache = {}
        with closing(contest._read_only(path)) as db:
            for (issue, target, loc, observed), p in matches.get("live", {}).items():
                reach, source, site, param, field, relation, unit = loc
                if not score.START <= issue <= score.END - 14 * DAY:
                    continue
                if heat:
                    if param != "water_temperature" or (issue, reach) not in shared:
                        continue
                    published, entry = shared[issue, reach]
                    if entry["kind"] != "river-routing":
                        continue
                else:
                    if source != "usgs" or param != "discharge" or reach not in ("passaic", "willamette", "green"):
                        continue
                    published = p.cycle.published if p else None
                if not p or p.baseline_kind != "captured_before_publication" or p.persistence is None:
                    excluded["no_captured_value"] += 1
                    continue
                day = score.day_number(target - published)
                if not (1 <= day <= 14 and score.START <= published <= score.END - 14 * DAY
                        and published < observed <= score.END):
                    continue
                assert loc[5] is None and unit == ("degC" if heat else "m3/s")
                key = (issue, loc)
                if key not in cache:
                    cache[key] = history(db, p, loc)
                if not cache[key]:
                    excluded["missing_or_ambiguous_snapshot"] += 1
                    continue
                rows, first, digest = cache[key]
                values = dict(published=p.model, held=p.persistence)
                if heat:
                    values["cycle"], values["trial"], fallback = thermal(
                        rows, first, issue, target, published, p.model, p.persistence)
                else:
                    values["trial"], fallback = flow(rows, p.cycle.origin, target, p.model, p.persistence)
                station = "/".join(loc[:3])
                hashes[station, issue] = digest
                errors = {k: (v - p.observation)**2 for k, v in values.items()}
                groups[station, issue // DAY][published, issue].append((day, errors, fallback))
        return []

    with patch.object(contest, "_variant_comparisons", audit):
        contest.build(path, obs, score.END)
    for (station, _), options in sorted(groups.items()):
        published, issue = min(options)
        records = options[published, issue]
        if len(set(d for d, *_ in records)) < 14:
            excluded["incomplete_start"] += 1
            continue
        bands = []
        for lo, hi in BANDS:
            samples = [(e, f) for d, e, f in records if lo <= d <= hi]
            scores = {k: math.fsum(e[k] for e, _ in samples) for k in samples[0][0]}
            bands.append(dict(n=len(samples), fallback=sum(f for _, f in samples), squares=scores))
        results.setdefault(station, []).append(dict(issue=issue, published=published,
                                                   history=hashes[station, issue], bands=bands))
    return dict(sites=results, exclusions=excluded)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    study = dict(start=score.START, end=score.END, bands=BANDS, regions={})
    for slug in ("columbia", "ny-harbor", "puget-sound", "sf-bay-delta"):
        outcome = screen(args.store / "ledger" / (slug + ".sqlite"), args.store / "fdmr.sqlite",
                         slug == "sf-bay-delta")
        study["regions"][slug] = outcome
        print(slug, {k: len(v) for k, v in outcome["sites"].items()}, outcome["exclusions"], flush=True)
    with args.destination.open("x", encoding="utf8") as out:
        json.dump(study, out, ensure_ascii=False, allow_nan=False, indent=2)
        out.write("\n")
