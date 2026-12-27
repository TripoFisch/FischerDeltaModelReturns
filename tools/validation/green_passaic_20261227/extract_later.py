"""Restore the two Passaic clock experiments from time-stamped records in read-only mode."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from fdmr_runner import contest, ledger  # noqa: E402

H = 3600
DAY = 24 * H
FIRST = int(datetime(2026, 12, 14, tzinfo=timezone.utc).timestamp())
STOP = FIRST + 10 * DAY
END = STOP + 3 * DAY + 6 * H
GAUGES = {"PINN4": "01381900", "LTFN4": "01389500"}


def find_records(db):
    table = {}
    for lid, site in GAUGES.items():
        table[lid] = {}
        rows = db.execute(
            """
            SELECT b.cycle,c.recorded,r.published,b.point,b.state
            FROM baseline_snapshots b JOIN cycles c USING(cycle,kind)
            JOIN publication_receipts r USING(cycle,kind) JOIN points p ON p.id=b.point
            WHERE b.kind='live' AND b.cycle BETWEEN ? AND ? AND p.reach='passaic' AND
            p.source='usgs' AND p.site=? AND p.parameter='discharge' AND p.relation IS NULL
            ORDER BY b.cycle,r.published""",
            (FIRST - DAY, STOP, site),
        )
        for issue, recorded, published, point, raw in rows:
            state = json.loads(raw)
            if state.get("persistence") is None:
                continue
            origin = min(issue, recorded)
            assert (
                0 < recorded <= published and state["origin"] == origin and state["captured_at"] == recorded
            )
            history = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
            digest = hashlib.sha256(history).hexdigest()
            assert digest == state["history_sha256"]
            obj = json.loads(history)
            assert obj["unit"] == state["unit"] == "m3/s" and len(obj["rows"]) == state["history_count"]
            assert all(
                t <= origin and written <= recorded and math.isfinite(v) for t, v, _, written in obj["rows"]
            )
            t, x, _, written = max(obj["rows"], key=lambda r: r[0])
            assert x == state["persistence"] and origin - t <= 6 * H and issue not in table[lid]
            table[lid][issue] = dict(
                issue=issue,
                recorded=recorded,
                origin=origin,
                published=published,
                point=point,
                history=digest,
                measured=t,
                written=written,
                held=x,
            )
    return table


def collect(store, archive):
    with (
        closing(contest._read_only(store / "ledger/ny-harbor.sqlite")) as db,
        closing(contest._read_only(store / "fdmr.sqlite")) as obs,
    ):
        snapshots = find_records(db)
        common = set.intersection(*(set(issues) for issues in snapshots.values()))
        result = {}
        for lid, site in GAUGES.items():
            ((sid, unit),) = obs.execute(
                "SELECT id,unit FROM series WHERE source='usgs' AND site=? AND parameter='discharge'", (site,)
            ).fetchall()
            assert unit == "m3/s"
            values = {
                t: v
                for t, v in obs.execute(
                    "SELECT t,value FROM obs WHERE series_id=? AND t BETWEEN ? AND ? AND value IS NOT NULL ORDER BY t",
                    (sid, FIRST, END),
                )
                if math.isfinite(v)
            }
            times = list(values)
            result[lid] = dict(site=site, issued=[], aligned=[])
            for day in range(FIRST, STOP, DAY):
                # Select by receipt alone. Missing observations never advance to another forecast.
                eligible = [
                    s
                    for s in common
                    if day <= s < day + DAY and snapshots[lid][s]["published"] <= STOP + 6 * H
                ]
                if eligible:
                    snap = snapshots[lid][min(eligible)]
                    pairs = []
                    for t, x in db.execute(
                        "SELECT t,value FROM predictions WHERE cycle=? AND point=? AND kind='live' AND t>? AND t<=? ORDER BY t",
                        (
                            snap["issue"],
                            snap["point"],
                            snap["published"],
                            min(END, snap["published"] + 14 * DAY),
                        ),
                    ):
                        assert math.isfinite(x)
                        j = ledger._nearest(times, t)
                        if j is not None and snap["published"] < times[j]:
                            pairs.append([t, times[j], x, values[times[j]]])
                    result[lid]["issued"].append(dict(**snap, pairs=pairs))
                else:
                    result[lid]["issued"].append(dict(date=day, reason="no shared stored issue"))

                offered = [row for row in archive[lid] if day <= row["issued"] < day + DAY]
                if not offered or not offered[0]["valid"]:
                    result[lid]["aligned"].append(dict(date=day, reason="missing or invalid issue"))
                    continue
                issue = offered[0]["issued"]
                prior = [
                    s for s in snapshots[lid].values() if s["published"] <= issue and s["issue"] <= issue
                ]
                snap = max(prior, key=lambda p: p["published"], default=None)
                if not snap or issue - snap["measured"] > 12 * H:
                    result[lid]["aligned"].append(dict(date=day, reason="no recent capture"))
                    continue
                pairs = [
                    [t, values[t]]
                    for t, _ in offered[0]["kcfs"]
                    if issue < t <= issue + 72 * H and t in values
                ]
                result[lid]["aligned"].append(dict(**snap, official_issue=issue, pairs=pairs))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    inputs = json.loads(Path(__file__).with_name("later-inputs.json").read_bytes())
    data = collect(args.store, inputs["issues"])
    with args.destination.open("x", encoding="utf8", newline="\n") as stream:
        json.dump(data, stream, separators=(",", ":"), allow_nan=False)
        stream.write("\n")
