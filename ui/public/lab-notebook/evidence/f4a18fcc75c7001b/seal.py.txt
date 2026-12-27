"""Save the first eligible Newberg forecast. No connection to future observations."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import sys
import time
import zlib

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "python")]
import travel  # noqa: E402
from sources import SITES  # noqa: E402
from fdmr_adapters import nwrfc, nwps  # noqa: E402
from fdmr_runner import contest  # noqa: E402

START = int(datetime(2026, 12, 27, 8, tzinfo=timezone.utc).timestamp())
END = START + 6 * 3600


def original(path):
    """Read only issued predictions and the matching issue-time observation snapshot."""
    with closing(contest._read_only(path)) as db:
        row = db.execute("""
          SELECT c.cycle, c.recorded, r.published FROM cycles c
          JOIN publication_receipts r USING(cycle,kind)
          WHERE c.kind='live' AND c.cycle BETWEEN ? AND ?
          ORDER BY c.cycle LIMIT 1""", (START, END)).fetchone()
        if not row:
            raise LookupError("No qualifying published cycle yet")
        cycle, recorded, published = row
        origin = min(recorded, cycle)
        assert 0 < recorded <= published <= time.time()
        rows = db.execute("""
          SELECT b.point,b.state FROM baseline_snapshots b JOIN points p ON b.point=p.id
          WHERE b.cycle=? AND b.kind='live' AND p.reach='willamette' AND p.source='usgs'
          AND p.site='14197900' AND p.parameter='discharge' AND p.relation IS NULL""", (cycle,)).fetchall()
        assert len(rows) == 1
        point, state = rows[0]
        state = json.loads(state)
        history = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
        assert sha256(history).hexdigest() == state["history_sha256"]
        assert state["origin"] == origin and state["captured_at"] == recorded
        snapshot = json.loads(history)
        assert snapshot["unit"] == state["unit"] == "m3/s"
        assert all(t <= origin and fetched <= recorded for t, _, _, fetched in snapshot["rows"])
        held = state["persistence"]
        assert math.isfinite(held) and held >= 0
        forecasts = db.execute("""
          SELECT t,value FROM predictions WHERE cycle=? AND point=? AND kind='live'
          AND t>? AND t<=? ORDER BY t""", (cycle, point, published, published + 14 * 86400)).fetchall()
        assert forecasts and all(math.isfinite(q) for _, q in forecasts)
        return dict(issue=cycle, recorded=recorded, published=published, origin=origin, held=held,
                    history=state["history_sha256"], original=forecasts)


def drivers(raw, origin):
    receipts = json.loads((HERE / "sources.json").read_bytes())["receipts"]

    def read(file, url):
        entry = receipts[file]
        body = (raw / file).read_bytes()
        assert entry["url"] == url and sha256(body).hexdigest() == entry["sha256"]
        return json.loads(body), entry["retrieved"]

    issues = []
    for lid in travel.LAGS:
        url = nwps.gauge_url(lid)
        meta, t1 = read(lid + ".json", url)
        fc, t2 = read(lid + "-fc.json", url + "/stageflow/forecast")
        record = dict(metadata=meta, forecast=fc, captured=max(t1, t2))
        check = nwrfc.parse(lid, SITES[lid], record)
        assert check.captured <= origin and 3600 <= origin - check.issued <= 86400
        points = [[t, p["secondary"]] for (t, _), p in zip(check.points, fc["data"], strict=True)]
        issues.append(dict(lid=lid, issued=check.issued, captured=check.captured, kcfs=points))
    return issues


def prepare(row, sources, sealed):
    assert row["published"] <= sealed and row["issue"] >= START and row["issue"] <= END
    assert len(sources) == 2 and all(s["issued"] <= s["captured"] <= row["origin"] for s in sources)
    chosen, last, predict = travel.translated(sources, row, 1)
    assert last and all(chosen.values())
    targets = [[t, model, predict(t)] for t, model in row["original"] if t > sealed]
    assert {(t - row["published"] - 1) // 86400 for t, *_ in targets} == set(range(14))
    info = {k: v for k, v in row.items() if k != "original"}
    return dict(**info, sealed=sealed, station="USGS 14197900", units="m3/s",
                inputs=sources, final_arrival=last, columns=["target", "published_model", "trial"],
                forecasts=targets)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("raw", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    row = original(args.ledger)
    data = prepare(row, drivers(args.raw, row["origin"]), math.ceil(time.time()))
    with args.destination.open("xb") as out:
        out.write((json.dumps(data, indent=2, allow_nan=False) + "\n").encode())
    assert time.time() < data["forecasts"][0][0]
    print(data["issue"], data["published"], data["sealed"], len(data["forecasts"]),
          sha256(args.destination.read_bytes()).hexdigest())
