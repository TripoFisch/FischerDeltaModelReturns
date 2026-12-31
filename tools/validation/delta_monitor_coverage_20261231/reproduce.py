"""Exercise the real forecast ledger in a disposable store. No score is backfilled."""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from fdmr_adapters.cdec import CdecAdapter, SOURCE
from fdmr_runner import delta, fetch, ledger
from fdmr_store import Store

STUDY = Path(__file__).resolve().parent
ROOT = STUDY.parents[2]
REGION = ROOT / "regions/sf-bay-delta"
PRIOR = STUDY.parent / "delta_cross_site_20261231"
sys.path.insert(0, str(PRIOR))
from network_stations import snapshot, require  # noqa: E402

EC = "specific_conductance"


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def signature(cycle):
    """Fingerprint the EC fields and coordinates touched by the two ledgers."""
    layers = [cycle, cycle / "versions/ours"]
    files = [p for d in layers for p in (d / "index.json", d / "geometry/delta.json",
                                         *sorted((d / "delta").glob("*.quality.fdf")))]
    hashes = {str(f.relative_to(cycle)): digest(f) for f in files}
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()


def ingest(folder, store, sites, info):
    """Replay the CDEC page stream through normal adapter screening in a new DB."""
    groups = []

    def replay(url):
        query = parse_qs(urlsplit(url).query)
        stations = query["Stations"][0].split(",")
        require(sorted(stations) == sites and query["SensorNums"] == ["100"] and query["dur_code"] == ["E"],
                "unexpected request")
        groups.append(len(stations))
        readings = []
        for site in stations:
            raw = gzip.decompress((folder / (site + ".json.gz")).read_bytes())
            require(hashlib.sha256(raw).hexdigest() == info["network"][site]["sha256"], "source hash")
            for row in json.loads(raw):
                require(row["stationId"] == site and row["durCode"] == "E" and row["SENSOR_NUM"] == 100,
                        "wrong sensor")
                readings.append(row)
        return readings

    adapter = CdecAdapter(store, client=SimpleNamespace(get_json=replay))
    tasks = []
    plan = SimpleNamespace(store=store, region_dir=REGION, start=info["first"], now=info["last"] + 1,
                           overlays=fetch.overlays.load(REGION), cdec=adapter, gauges_too=True, fresh_s=0,
                           attempt=lambda label, fn: tasks.append((label, fn)))
    fetch.plan_delta_feeds(plan)
    added = sum(fn() for label, fn in tasks if "verification stations" in label)
    require(groups == [len(sites)], "expected one group")
    return dict(request_groups=groups, adapter_records=added)


def capture(file, cycle, store, sites, info):
    """Run version-specific publication and baseline capture with the same wire format."""
    top = read(cycle / "index.json")
    issue = ledger.stamp(top["now"])
    db = ledger.connect(file)
    old, coverage, pairs = {}, {}, {}
    try:
        for entry in top["versions"]["list"]:
            folder = cycle / entry["path"]
            index = read(folder / "index.json")
            own = None if not entry["path"] else set(entry["own"])
            kind = "live:" + entry["id"] if own else "live"
            require(index["version"] == entry["id"] and ledger.stamp(index["now"]) == issue, "wrong archive")
            total = ledger.record(db, REGION, folder, index, store, kind=kind, only=own)
            require(total > 0, "empty ledger")
            require(not ledger.record(db, REGION, folder, index, store, kind=kind, only=own), "duplicate")
            rows = db.execute("""SELECT p.reach,p.source,p.site,p.parameter,p.field,p.element,
                                        p.name,p.relation,v.t,v.value,v.source
                                 FROM predictions v JOIN points p ON p.id=v.point
                                 WHERE v.kind=? ORDER BY p.site,p.parameter,p.field,p.reach,p.element,v.t""",
                              (kind,)).fetchall()
            require(total == len(rows), "missing ledger rows")
            keep = [row for row in rows if row[2] not in sites or row[3] != EC]
            old[kind] = keep
            additions = [r for r in rows if r[2] in sites and r[3] == EC]
            require(all(r[0] == "delta" and r[1] == SOURCE and r[4] == "ec" and r[10] is None for r in additions),
                    "unexpected comparison")
            links = read(PRIOR / "receipt.json")["mapping"]
            branch = "model" if entry["id"] == "ours" else "reference"
            require(all(row[5] == links[row[2]][branch]["index"] for row in additions), "changed field location")
            pairs[kind] = [(r[2], r[8]) for r in additions]
            counts = Counter(s for s, _ in pairs[kind])
            coverage[kind] = dict(unchanged_predictions=len(keep), added_predictions=len(additions),
                                  unique_sites=len(counts), per_site=sorted(set(counts.values())))
        require(pairs["live"] == pairs["live:ours"], "timings differ")
        matches = list(ledger._matches(db, store, issue, info["last"]))
        actual = {k: sorted((p["site"], t, v) for p, kind, _, t, v, *_ in matches
                            if kind == k and p["site"] in sites and p["parameter"] == EC)
                  for k in pairs}
        require(actual["live"] == actual["live:ours"], "unpaired observations")
        # The test never marks this exercise as the real publication.
        require(not db.execute("SELECT COUNT(*) FROM publication_receipts").fetchone()[0], "fake receipt")
        for kind in coverage:
            coverage[kind].update(test_matches=len(actual[kind]),
                                  matched_sites=len({s for s, _, _ in actual[kind]}))
        histories = db.execute("""SELECT b.kind,p.site,b.state FROM baseline_snapshots b
                                 JOIN points p ON p.id=b.point WHERE p.parameter=?""", (EC,)).fetchall()
        require(sum(site in sites for _, site, _ in histories) == sum(r["unique_sites"] for r in coverage.values()),
                "absent baseline")
        for kind, site, encoded in histories:
            if site in sites:
                st = json.loads(encoded)
                require(st["unit"] == "uS/cm" and st["origin"] == issue and st["history_count"] > 0,
                        "incomplete observation archive")
        return old, coverage
    finally:
        db.close()


def run(cycle, prior_db, folder, work):
    receipt = read(PRIOR / "receipt.json")
    cfg = delta.load(REGION)
    require(not cfg["assimilation"]["use"], "unexpected analysis enablement")
    info, rows, _ = snapshot(folder)
    sites = sorted(site for site, target in receipt["mapping"].items()
                   if target["cohort"] == "absent" and target["eligible"])
    observations = fetch.overlays.load(REGION)
    checks = delta.conductance_checks(cfg, observations)
    require(sorted(c["site"] for c in checks) == sites and len(sites) == 17, "unexpected registered sites")
    for c in checks:
        link = receipt["mapping"][c["site"]]
        require(c["point"] == link["point"] and c["channel"] == link["channel"] and
                abs(c["distance"] * .3048 - link["distance_m"]) < 1e-6, "moved station")
    require(info["saved_at"] > ledger.stamp(read(cycle / "index.json")["now"]), "wrong acquisition")
    original = signature(cycle)
    with TemporaryDirectory(dir=work) as temp:
        temp = Path(temp)
        file = temp / "observations.sqlite"
        shutil.copyfile(prior_db, file)
        store = Store(file)
        try:
            require(not any(store.latest(SOURCE, s, EC) for s in sites), "not a pre-registration store")
            original_obs = dict(observations)
            del original_obs["conductance_verification"]
            with patch.object(fetch.overlays, "load", lambda _: original_obs):
                old, control = capture(temp / "old.sqlite", cycle, store, sites, info)
            require(not any(r["added_predictions"] for r in control.values()), "unexpected prior coverage")
            intake = ingest(folder, store, sites, info)
            for site in sites:
                observed = store.values(SOURCE, site, EC, info["first"], info["last"] + 1, present=True)
                require(observed and all(r.t in rows[site] and rows[site][r.t][0] == r.value for r in observed),
                        "adapter differs from separate station intake")
            retained, counts = capture(temp / "new.sqlite", cycle, store, sites, info)
            require(retained == old, "changed historical point, value or time")
            require(all(r["unique_sites"] == r["matched_sites"] == len(sites) for r in counts.values()),
                    "incomplete new support")
        finally:
            store.close()
    require(signature(cycle) == original, "input modified")
    return dict(stations=sites, archive_sha256=original, prior_sha256=digest(prior_db),
                registration_sha256=digest(PRIOR / "receipt.json"), source_sha256=digest(folder / "sources.json"),
                acquisition=info["saved_at"], window_end=info["last"], analysis=False,
                clocks="Retrieved after the original issue. No public receipt or retroactive accuracy score.",
                fetch=intake, ledgers=counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "prior_db", "folder", "work"):
        parser.add_argument(key, type=Path)
    print(json.dumps(run(**vars(parser.parse_args())), indent=2, sort_keys=True))
