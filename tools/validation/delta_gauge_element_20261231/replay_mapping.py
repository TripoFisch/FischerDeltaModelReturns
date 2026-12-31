"""Reconcile actual published points, two model grids and the paired score clock."""

import argparse
import csv
import json
import tomllib
from collections import defaultdict
from contextlib import closing
from pathlib import Path

from fdmr_runner import contest, ledger, overlays

from delta_gauge_identity import (
    CARDS,
    EC,
    GRID_551,
    GRID_553,
    REGION,
    TARGETS,
    TEMP,
    FrozenStore,
    anchors,
    grid,
    iso,
    only,
    read,
    replay,
    station_meta,
    verify,
    write,
)


def signatures(rows):
    return {
        (r["source"], r["site"], r["parameter"], r["field"], r["slot"]) for r in rows
    }


def historical(db, ids, latest, report):
    """A missing point is recorded as absent, never converted to another reach."""
    cycles = {}
    for t, kind, made, pub in db.execute(
        "SELECT cycle,kind,made,published FROM cycles LEFT JOIN publication_receipts "
        "USING (cycle,kind) ORDER BY cycle,kind"
    ):
        idx = ledger._made(made)
        version = idx.get("model_version", {}) or {}
        size = next(r["elements"] for r in idx["reaches"] if r["id"] == "delta")
        assert size in (551, 553)
        cycles[t, kind] = (pub, version.get("region"), size)

    by_issue = defaultdict(dict)
    for t, kind, src, site, param, field, slot in db.execute(
        """SELECT DISTINCT p.cycle,p.kind,q.source,q.site,q.parameter,q.field,q.element
        FROM predictions p JOIN points q ON p.point=q.id WHERE q.reach='delta'"""
    ):
        row = by_issue[t, kind]
        key = src, site, param, field
        assert key not in row and 0 <= slot < cycles[t, kind][2]
        row[key] = slot
    assert set(by_issue) == set(cycles)
    for kind, rows in latest.items():
        t = max(t for t, k in cycles if k == kind)
        assert {(*key, n) for key, n in by_issue[t, kind].items()} == signatures(rows)

    # Scan every shared site and field, not only the published scorecard.
    shared = 0
    for (t, kind), row in by_issue.items():
        if kind != "live" or (t, "live:ours") not in by_issue:
            continue
        other = by_issue[t, "live:ours"]
        for key in row.keys() & other.keys():
            shared += 1
            assert row[key] == other[key]

    grouped = defaultdict(list)
    log = []
    for (t, kind), row in sorted(by_issue.items()):
        pub, version, size = cycles[t, kind]
        for (src, site, param, field), slot in sorted(row.items()):
            grouped[kind, src, site, param, field, slot].append(t)
            if (
                site in TARGETS
                and param in (EC, TEMP)
                and kind in ("live", "live:ours")
            ):
                log.append(
                    {
                        "issue": iso(t),
                        "published": iso(pub),
                        "kind": kind,
                        "site": site,
                        "parameter": param,
                        "slot": slot,
                        "channel_if_same_order": ids[slot],
                        "elements": size,
                        "region": version,
                    }
                )
    groups = [
        {
            "kind": k,
            "source": src,
            "site": site,
            "parameter": param,
            "field": field,
            "slot": n,
            "channel_if_same_order": ids[n],
            "first": iso(min(ts)),
            "last": iso(max(ts)),
            "issues": len(ts),
        }
        for (k, src, site, param, field, n), ts in sorted(grouped.items())
    ]

    pubs = {(iso(pub), kind): t for (t, kind), (pub, _, _) in cycles.items() if pub}
    score = []
    for card in report["regions"][REGION]:
        param = card["parameter"]
        for site, days in sorted(card["sites"].items()):
            slots = []
            for stamp in card["startsUTC"]:
                t = pubs[stamp, "live"]
                assert t == pubs[stamp, "live:ours"]
                choices = [
                    n
                    for (_, k, p, _), n in by_issue[t, "live"].items()
                    if k == site and p == param
                ]
                other = [
                    n
                    for (_, k, p, _), n in by_issue[t, "live:ours"].items()
                    if k == site and p == param
                ]
                assert choices == other and len(choices) == 1
                slots.extend(choices)
            assert len(slots) == 24 and len(set(slots)) == 1
            now = next(
                r
                for r in latest["live"]
                if r["site"] == site and r["parameter"] == param
            )
            score.append(
                {
                    "site": site,
                    "parameter": param,
                    "slot": slots[0],
                    "channel_if_same_order": ids[slots[0]],
                    "current_slot": now["slot"],
                    "current_channel": now["channel"],
                    "starts": len(slots),
                    "pairs": sum(d[0] for d in days),
                }
            )
    return groups, log, score, shared


def verify_target(log, score):
    # Earlier live history at MSL also used slot 483. The Dec 26 time is
    # the switch back from 492, not the first appearance of 483.
    for kind in ("live", "live:ours"):
        rows = [
            r
            for r in log
            if r["kind"] == kind and r["site"] == "MSL" and r["parameter"] == EC
        ]
        last = max(r["issue"] for r in rows if r["slot"] == 492)
        first = next(r for r in rows if r["issue"] > last)
        assert last == "2026-12-26T20:45:00Z"
        assert first["issue"] == "2026-12-26T21:15:00Z"
        assert first["published"] == "2026-12-26T22:11:02Z"
        assert all(r["slot"] == 483 for r in rows if r["issue"] > last)
    assert all(r["slot"] == 41 for r in log if r["site"] == "PPT")
    assert [
        (r["site"], r["slot"], r["current_slot"])
        for r in score
        if r["slot"] != r["current_slot"]
    ] == [("MSL", 492, 483)]
    assert sum(r["pairs"] for r in score) == 67679 and len(score) == 30


def check_verifier():
    first = contest._Point(
        "delta", "cdec", "PPT", EC, "ec", 41, "Prisoners Point", None, EC, "uS/cm"
    )
    alt = contest._Point(
        "delta", "cdec", "PPT", EC, "ec", 40, "Prisoners Point", None, EC, "uS/cm"
    )
    assert first.physical == alt.physical


def run(repo, store, archive, geometry, other, out):
    validation = repo / "tools" / "validation"
    region = repo / "regions" / REGION
    dsm = tomllib.loads((region / "dsm2.toml").read_text())
    cfg = overlays.load(region)
    path = validation / "delta_halfday_20261231" / "paired-12h.json"
    verify(path, CARDS)
    cards = read(path)
    source = dict(station_meta(geometry))
    with (validation / "bay_reaches_20261229" / "analogue-shape.csv").open() as f:
        sequences = defaultdict(list)
        for row in csv.DictReader(f):
            sequences[row["case"]].append(int(row["channel"]))
    raw, ref = grid(archive, GRID_551)
    ours, ids = grid(archive / "versions" / "ours", GRID_553)
    assert len(sequences) == 6 and all(order == ref for order in sequences.values())
    assert len(ref) == 551 and ids == ref + [902, 903]

    with closing(FrozenStore(store / "fdmr.sqlite")) as obs:
        latest = {}
        latest["live"], optional = replay(region, archive, obs, "live", raw, cfg, dsm)
        latest["live:ours"], other_optional = replay(
            region, archive / "versions" / "ours", obs, "live:ours", ours, cfg, dsm
        )
    assert optional == other_optional and len(optional) == 17
    assert signatures(latest["live"]) == signatures(latest["live:ours"])
    anchors_table = list(anchors(source, raw, cfg, dsm, latest["live"]))
    with closing(only(store / "ledger" / (REGION + ".sqlite"))) as db:
        groups, log, score, shared = historical(db, ids, latest, cards)
    verify_target(log, score)
    check_verifier()

    applications = []
    for root in (archive / "versions" / "ours", other):
        index = read(root / "index.json")
        entry = next(r for r in index["reaches"] if r["id"] == "delta")
        check = entry["transport_checks"]["salt_start"]
        registered = {c["site"]: c["channel"] for c in dsm["shadow"]["salt_start"]}
        for item in check["gauges"]:
            assert item["channel"] == registered[item["site"]]
            if item["site"] == "PPT":
                applications.append(
                    {
                        "cycle": index["now"],
                        "reach_time": iso(check["issue"]),
                        "channel": item["channel"],
                        "hours": item["hours"],
                        "skipped": item.get("skipped"),
                    }
                )
    assert [r["channel"] for r in applications] == [42, 42]
    assert not applications[0]["skipped"] and applications[1]["skipped"]
    out.mkdir()
    write(out / "points.csv", latest["live"] + latest["live:ours"])
    write(out / "coordinates.csv", anchors_table)
    write(out / "history.csv", groups)
    write(out / "switches.csv", log)
    write(out / "scorecard.csv", score)
    summary = {
        "shared_fields": shared,
        "station_pages": len(source),
        "grid_sizes": [len(ref), len(ids)],
        "extra_ids": ids[len(ref) :],
        "verification_only": optional,
        "assimilation_use": dsm["assimilation"]["use"],
        "ppt_salt_start": applications,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "store", "archive", "geometry", "other", "out"):
        p.add_argument(key, type=Path)
    run(**vars(p.parse_args()))
