"""Receipt-based station verification. Runs offline against a consistent private copy of the operating store."""
import argparse
from collections import Counter, defaultdict, namedtuple
from contextlib import closing
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
from statistics import median
import tempfile

import numpy as np
from fdmr_runner import contest, ledger, tidal_scores

DAY = 86400
HALF = DAY // 2
BAY = "sf-bay-delta"
REGIONS = (BAY, "rhine-meuse", "columbia", "ny-harbor", "puget-sound",
           "venice-lagoon", "bosporus", "humboldt-bay", "mississippi-atchafalaya")
AREAS = {"bay": "San Francisco Bay", "river": "Sacramento River", "coast": "Pacific coast",
         "delta": "Delta", "cache": "Cache Creek", "feather": "Feather River",
         "cosumnes": "Cosumnes River", "merced": "Merced River", "san_joaquin": "San Joaquin River",
         "stanislaus": "Stanislaus River", "tuolumne": "Tuolumne River", "yuba": "Yuba River",
         "ijssel": "IJssel", "maas": "Meuse", "nederrijn": "Nederrijn", "waal": "Waal",
         "tidal": "Tidal channel", "willamette": "Willamette River", "green": "Green River",
         "passaic": "Passaic River", "dese": "Dese River"}
BANDS = {
    "discharge": ("River flow", "m3/s", "m³/s", [10, 50, 100]),
    "salinity": ("Salinity", "psu", "PSU", [0.5, 1, 2]),
    "specific_conductance": ("Conductivity", "uS/cm", "µS/cm", [100, 250, 500]),
    "water_temperature": ("Water temperature", "degC", "°C", [0.5, 1, 2]),
    "level": ("Water level", "cm", "cm", [5, 10, 20]),
    "change": ("Hourly water-level change", "cm", "cm", [5, 10, 20]),
    "ssc": ("Suspended sediment from turbidity", "mg/L", "mg/L", [5, 10, 20]),
}
NOTES = {"coast_tide": ("The Pacific grid reaches Point Reyes. Its NOAA source reports values three hours apart. "
                        "We check the hourly rise or fall shown on the map, including the extension beyond NOAA's forecast."),
         "bay_tide": ("The gauge and forecast both cover the same full hour. This measures the rise or fall, not the height above sea level. "
                      "Bay levels use NOAA forecasts followed by an extension. Martinez also helps drive the Delta. Point Reyes lies outside the grid limit."),
         "boundary": "This gauge checks the edge of the model. It cannot establish accuracy inside the estuary.",
         "section": "The model samples the gauge section directly. These stations were not set aside as independent checks.",
         "regional": "These gauges are regional proxies, away from the modeled channel.",
         "proxy": "The gauge measures cloudiness. A station-specific conversion estimates sediment concentration."}

Site = namedtuple("Site", "reach source id name parameter role")
Sample = namedtuple("Sample", "issued day target t error observed")
Offer = namedtuple("Offer", "pub cycle version samples")
def stamp(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def lead(target, published):
    return (target - published - 1) // DAY + 1


def encoded(v):
    return json.dumps(v, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def describe(metadata):
    return tuple(metadata.get(k) or "unknown" for k in ("release", "code", "region", "calibration"))


def entries(store, region, start, end, inventory, audit):
    """Only issued estimates at mapped gauges. Track the first offering per UTC half day."""
    with closing(contest._read_only(store / "ledger" / (region + ".sqlite"))) as db, \
         closing(contest._read_only(store / "fdmr.sqlite")) as measurements:
        obs = contest._Observations(measurements)
        points = {}
        readings = {}
        labels = {}
        for pid, reach, source, site, param, field, label, relation in db.execute(
            "SELECT id, reach, source, site, parameter, field, name, relation FROM points ORDER BY id DESC"):
            if source == "ispra" and param == "discharge":
                # A reconstructed rain-driven discharge is not a measured flow.
                audit["reconstructedFlowMappings"] += 1
                continue
            what = "ssc" if relation else param
            name = labels.setdefault((reach, source, site, what), label or site)
            key = Site(reach, source, site, name, what, "proxy" if relation else "gauge")
            units = "mg/L" if relation else obs.unit(source, site, param)
            if units is not None and units != BANDS[what][1]:
                raise ValueError((key, units))
            inventory.add(key)
            points[pid] = key
            if key not in readings:
                _, ts, values = ledger._readings(obs, source, site, param, relation, start, end)
                keep = np.isfinite(values) & (ts <= end)
                readings[key] = ts[keep], values[keep]
        stored = set()
        for issue, kind, recorded, made, pub in db.execute(
            "SELECT cycle,kind,recorded,made,published FROM cycles JOIN publication_receipts USING(cycle,kind) "
            "WHERE published>=? AND published<? AND kind IN ('live','live:ours') ORDER BY published,cycle,kind",
            (start, end)):
            if not 0 < recorded <= pub or issue > pub or issue < start:
                audit["excludedIssueTime"] += 1
                continue
            metadata = ledger._made(made) or {}
            if kind == "live:ours" and (region != BAY or metadata.get("version") != "ours"):
                audit["excludedVariant"] += 1
                continue
            version = describe(dict(metadata.get("model_version") or {}, release=metadata.get("release")))
            slot = pub // HALF
            offers = defaultdict(dict)
            for pid, target, value in db.execute(
                "SELECT point,t,value FROM predictions WHERE cycle=? AND kind=? AND t>? AND t<=?",
                (issue, kind, pub, min(pub + 14 * DAY, issue + ledger.LEADS_S[-1]))):
                key = points.get(pid)
                if key is None or (key, slot) in stored:
                    continue
                if region == BAY and (key.reach == "delta") != (kind == "live:ours"):
                    continue
                if value is None or not math.isfinite(value) or ledger._band(target - issue) is None:
                    continue
                m = offers[key]
                m[target] = value if target not in m else None
            for key, values in offers.items():
                stored.add((key, slot))
                ts, obs_values = readings[key]
                chosen = {}
                for target, value in values.items():
                    if value is None:
                        audit["ambiguousTarget"] += 1
                        continue
                    if target > end:
                        continue
                    idx = ledger._nearest(ts, target)
                    if idx is None or int(ts[idx]) <= pub:
                        audit["missingReading"] += 1
                        continue
                    t = int(ts[idx])
                    if t in chosen:
                        audit["reusedWithinIssue"] += 1
                    ref = float(obs_values[idx])
                    sample = Sample(pub, lead(target, pub), target, t, value - ref, ref)
                    chosen[t] = min(sample, chosen.get(t, sample), key=lambda x: (abs(x.target - t), x.target))
                yield key, Offer(pub, issue, version, list(chosen.values()))


def issued_bay_tides(store, start, end, inventory, audit):
    """Score identical one-hour intervals. Never estimate a datum from future data."""
    import hashlib
    import zlib

    archive = store / "issued-bay-tides.sqlite"
    if not archive.exists():
        return  # Reproduces the original scorecard before capture began.
    with closing(contest._read_only(archive)) as db, \
            closing(contest._read_only(store / "ledger" / (BAY + ".sqlite"))) as journal, \
            closing(contest._read_only(store / "fdmr.sqlite")) as obs:
        picked, actual = set(), {}
        for token, cycle, pub, proof, sha, compressed in db.execute(
                "SELECT token,issue,published,captured,sha256,payload FROM issues "
                "WHERE published>=? AND published<? AND captured<=? ORDER BY published,issue",
                (start, end, end)):
            row = journal.execute(
                "SELECT made,recorded,published FROM cycles JOIN publication_receipts USING(cycle,kind) "
                "WHERE kind='live' AND cycle=?", (cycle,)).fetchone()
            if (not row or not token or (ledger._made(row[0]) or {}).get("publication_token") != token
                    or row[2] != pub or not 0 < row[1] <= pub or not start <= cycle <= pub <= proof):
                audit["unverifiedTideIssue"] += 1
                continue
            raw = zlib.decompress(compressed)
            if hashlib.sha256(raw).hexdigest() != sha:
                raise ValueError("invalid Bay tide archive checksum")
            recorded = json.loads(raw)
            version = describe(dict(recorded["model"] or {}, release=recorded["release"]))
            for st in recorded["sites"]:
                reach = st.get("reach", "bay")
                role = "coast_tide" if reach == "coast" else "bay_tide"
                key = Site(reach, "noaa-tides", st["id"], st["name"], "change", role)
                if st["element"] is None:
                    # Unsupported gauges remain in the inventory. The label
                    # of an actual coastal forecast takes precedence below.
                    key = key._replace(reach="unmatched")
                inventory.add(key)
                if st["element"] is None or st["distance"] > 2000:
                    audit["outsideBayGrid"] += 1
                    continue
                levels = dict(st["levels_m"])
                candidates = sorted(t for t in levels if t % 3600 == 0 and t - 3600 in levels
                                    and proof < t - 3600 and t <= pub + 14 * DAY)
                slot = key.id, pub // HALF
                if not candidates or slot in picked:
                    continue
                picked.add(slot)  # Select the issue before testing measurement coverage.
                if key.id not in actual:
                    actual[key.id] = {t: v for t, v in obs.execute(
                        "SELECT t,value FROM series s JOIN obs o ON s.id=o.series_id "
                        "WHERE source='noaa-tides' AND site=? AND parameter='water_level' AND unit='m' "
                        "AND t>? AND t<=? AND t%3600=0 AND value IS NOT NULL",
                        (key.id, start, end)) if math.isfinite(v)}
                values = actual[key.id]
                samples = []
                for t in candidates:
                    if t > end:
                        break
                    if t not in values or t - 3600 not in values:
                        audit["missingTideEndpoint"] += 1
                        continue
                    change = 100 * (values[t] - values[t - 3600])
                    error = 100 * (levels[t] - levels[t - 3600]) - change
                    samples.append(Sample(pub, lead(t, pub), t, t, error, change))
                yield key, Offer(pub, cycle, version, samples)


def tidal(store, region_dir, start, end, inventory, audit):
    if not (region_dir / "tidal_scores.toml").exists():
        return
    dbpath = store / ("tidal-scores-" + region_dir.name + ".sqlite")
    gauges = tidal_scores.gauges_for(region_dir)
    keys = {g.site: Site("tidal", g.source, g.site, g.name,
                         "discharge" if g.measure == "flow" else g.measure,
                         "section" if g.section is not None and g.role == "regional" else g.role)
            for g in gauges}
    inventory.update(keys.values())
    if not dbpath.exists():
        audit["missingTidalArchive"] += len(gauges)
        return
    with closing(contest._read_only(dbpath)) as db, \
         closing(contest._read_only(store / "fdmr.sqlite")) as obs:
        readings = {g.site: tidal_scores.observations(db, obs, g, start, end) for g in gauges}
        used = set()
        # Each issue holds all stations. Decode it once, regardless of the
        # size of the network, and retain the first valid half-day per site.
        for pub, clock, version, raw, proof in db.execute(
            "SELECT published, clock, version, predictions, proof FROM issues "
            "WHERE published>=? AND published<? AND proof IN ('receipt','current') ORDER BY published,token",
            (start, end)):
            if clock < pub:
                continue
            active = [g for g in gauges if (g.site, pub // HALF) not in used
                      and (g.section is None or proof == "receipt")]
            if not active:
                continue
            group = json.loads(raw)
            for g in active:
                predictions = group.get(g.site, [])
                fields = {t: v for t, v in predictions if clock < t <= pub + DAY * 14 and math.isfinite(v)}
                if not fields:
                    continue
                if len(fields) != len({t for t, _ in predictions if clock < t <= pub + DAY * 14}):
                    raise ValueError("nonfinite tidal prediction")
                if len(predictions) != len(set(t for t, _ in predictions)):
                    raise ValueError("ambiguous tidal predictions")
                used.add((g.site, pub // HALF))
                samples = [Sample(pub, lead(t, pub), t, t, val - ref, ref)
                           for t, val, ref in tidal_scores.pairs(g, fields, readings[g.site], clock, start, end)]
                yield keys[g.site], Offer(pub, pub, describe(json.loads(version)), samples)


def summarize(group, bands, flow):
    sites, issued = [], set()
    for key, samples in sorted(group.items(), key=lambda item: item[0].name):
        if not samples:
            continue
        dates = {s.issued for s in samples}
        issued.update(dates)
        site = dict(id=key.id, name=key.name, source=key.source, reach=key.reach,
                    area=' / '.join(AREAS.get(r, r) for r in key.reach.split('/')), issued=len(dates), targets=len({s.t for s in samples}),
                    error=math.sqrt(math.fsum(s.error ** 2 for s in samples) / len(samples)),
                    pairs=len(samples), hits=[sum(abs(s.error) <= b for s in samples) for b in bands])
        if flow:
            nonzero = [s for s in samples if s.observed != 0]
            site["relative"] = dict(pairs=len(nonzero), hits=sum(abs(s.error) <= 0.1 * abs(s.observed) for s in nonzero))
        sites.append(site)
    result = dict(pairs=sum(s["pairs"] for s in sites), issued=len(issued), stations=len(sites),
                  targets=sum(s["targets"] for s in sites), sites=sites,
                  hits=[sum(s["hits"][i] for s in sites) for i in range(len(bands))],
                  error=median(s["error"] for s in sites) if sites else None)
    if flow:
        result["relative"] = {k: sum(s["relative"][k] for s in sites) for k in ("pairs", "hits")}
    return result


def unique_checks(inventory, offers):
    """Nine Bay temperature gauges have more than one reach. One score per source, site and quantity."""
    def identity(key):
        return key.source, key.id, key.parameter

    areas = defaultdict(set)
    labels = {}
    for key in sorted(inventory):
        labels.setdefault(identity(key), key)
    first = {}
    for key, offer in sorted(offers, key=lambda r: (r[1].pub, r[0].reach != "delta", r[0])):
        code = identity(key)
        first.setdefault((code, offer.pub // HALF), (key, offer))
    for (code, _), (key, _) in first.items():
        areas[code].add(key.reach)
    for code, reaches in areas.items():
        labels[code] = labels[code]._replace(reach="/".join(sorted(reaches)))
    return set(labels.values()), [(labels[code], offer) for (code, _), (_, offer) in first.items()]


def last_matched_lead(group):
    """Last scored target of each station-issue, measured from publication."""
    ends = {}
    for site, samples in group.items():
        for s in samples:
            key = (site, s.issued)
            ends[key] = max(ends.get(key, 0), s.target - s.issued)
    if not ends or not all(13 * DAY < v <= 14 * DAY for v in ends.values()):
        raise ValueError("Incomplete last-day support")
    return dict(count=len(ends), minSeconds=min(ends.values()),
                medianSeconds=median(ends.values()), maxSeconds=max(ends.values()))


def tabulate(inventory, offers, end):
    inventory, offers = unique_checks(inventory, offers)
    assert len({(k, o.pub // HALF) for k, o in offers}) == len(offers)
    grouped = defaultdict(lambda: defaultdict(list))
    forecast, matched, full = set(), set(), set()
    versions = defaultdict(set)
    for key, offer in offers:
        forecast.add(key)
        if not offer.samples:
            continue
        matched.add(key)
        assert len({s.t for s in offer.samples}) == len(offer.samples)
        assert all(offer.pub < s.t <= end and offer.pub < s.target <= end
                   and 1 <= s.day <= 14 and s.issued == offer.pub for s in offer.samples)
        complete = (offer.pub + 14 * DAY <= end and len({s.day for s in offer.samples}) == 14)
        if complete:
            full.add(key)
        category = key.parameter, key.role, complete
        versions[category].add(offer.version)
        grouped[category][key].extend(offer.samples)
    coverage = dict(configured=len(inventory), forecast=len(forecast), matched=len(matched), mature=len(full))
    measures = []
    for cat, group in sorted(grouped.items(), key=lambda kv: (not kv[0][2], kv[0][0], kv[0][1])):
        param, role, complete = cat
        label, _, unit, bands = BANDS[param]
        label += {"section": " · no independent holdout", "regional": " · regional proxy", "boundary": " · boundary",
                  "bay_tide": " · Bay", "coast_tide": " · coast"}.get(role, "")
        days = []
        for day in range(1, 15):
            selection = {k: [s for s in v if s.day == day] for k, v in group.items()}
            result = summarize(selection, bands, param == "discharge")
            days.append(dict(day=day, **result))
        total = summarize(group, bands, param == "discharge")
        assert total["pairs"] == sum(d["pairs"] for d in days)
        assert not complete or all(d["stations"] == total["stations"] for d in days)
        measures.append(dict(parameter=param, label=label, unit=unit, thresholds=bands, complete=complete,
                             role=role, note=NOTES.get(role), days=days, total=total,
                             releases=sorted({r[0] for r in versions[cat]}), builds=len(versions[cat])))
        if complete:
            measures[-1]["lastMatch"] = last_matched_lead(group)
    reason = None if measures else "No published estimate could be paired with a later measurement."
    return dict(measures=measures, coverage=coverage, reason=reason)


def run(store, regions, end):
    start = end - 30 * DAY
    data = dict(asOf=stamp(end), start=stamp(start), regions={})
    for region in REGIONS:
        inventory, audit = set(), Counter()
        offers = list(entries(store, region, start, end, inventory, audit))
        if region == BAY:
            offers.extend(issued_bay_tides(store, start, end, inventory, audit))
        offers.extend(tidal(store, regions / region, start, end, inventory, audit))
        assert len({(k, o.pub // HALF) for k, o in offers}) == len(offers)
        data["regions"][region] = tabulate(inventory, offers, end)
        if region == BAY:
            data["regions"]["delta"] = tabulate({k for k in inventory if k.reach == "delta"},
                                              [(k, o) for k, o in offers if k.reach == "delta"], end)
        print(region, data["regions"][region]["coverage"], dict(audit), flush=True)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("store", "regions", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--as-of", required=True, help="UTC cutoff YYYY-MM-DDTHH:00:00Z, 00 or 12 UTC")
    args = parser.parse_args()
    cutoff = datetime.strptime(args.as_of, "%Y-%m-%dT%H:00:00Z").replace(tzinfo=timezone.utc)
    if cutoff.hour not in (0, 12) or cutoff > datetime.now(timezone.utc):
        parser.error("choose a completed UTC half day")
    data = run(args.store, args.regions, int(cutoff.timestamp()))
    with tempfile.TemporaryDirectory(dir=args.output.parent) as work:
        path = Path(work) / "verified.json"
        path.write_text(encoded(data) + "\n", encoding="utf8")
        os.replace(path, args.output)
