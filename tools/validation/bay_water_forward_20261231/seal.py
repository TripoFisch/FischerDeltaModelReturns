"""One private prospective comparison. Never replace a sealed issue."""
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.bay_quality_inheritance_20261231 import inherit  # noqa: E402
from fdmr_runner import baseline_archive  # noqa: E402

tail = inherit.tail
paired, score, DAY = tail.paired, tail.score, tail.score.DAY
CYCLE = int(datetime(2026, 12, 31, 1, 15, tzinfo=timezone.utc).timestamp())
PUB = int(datetime(2026, 12, 31, 2, 24, 41, tzinfo=timezone.utc).timestamp())
START = int(datetime(2026, 12, 31, 6, tzinfo=timezone.utc).timestamp())
STOP = START + 14 * DAY
METHODS = ("issued", "hold", "earlierLocal", "atPublication", "source", "blend")


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))+"\n").encode()


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def previous(db, site, kind):
    prior = db.execute(
        "SELECT b.state,r.published FROM baseline_snapshots b JOIN publication_receipts r "
        "USING (cycle,kind) JOIN points p ON p.id=b.point WHERE b.kind=? AND p.reach=? "
        "AND p.source=? AND p.site=? AND p.parameter=? AND p.relation IS NULL AND r.published<? "
        "AND r.published>=? ORDER BY r.published DESC,b.cycle DESC,p.id DESC LIMIT 1",
        (kind, site.reach, site.source, site.id, site.parameter, CYCLE, CYCLE-DAY)).fetchone()
    if prior:
        state = json.loads(prior[0])
        history = inherit.unpack(state, prior[1], CYCLE, score.BANDS[site.parameter][1])
        return history, dict(snapshot=state["history_sha256"], published=prior[1])
    return (np.array([]), np.array([])), None


def calculate(db):
    fields = {}
    receipts = {}
    for kind in ("live", "live:ours"):
        metadata, recorded, published = db.execute(
            "SELECT c.made,c.recorded,r.published FROM cycles c JOIN publication_receipts r USING(cycle,kind) "
            "WHERE c.cycle=? AND c.kind=?", (CYCLE, kind)).fetchone()
        assert published == PUB and 0 < recorded <= PUB < START
        if kind == "live:ours":
            assert score.ledger._made(metadata)["version"] == "ours"
        last = tail.cutoff(db, CYCLE)
        for pid, reach, source, site, parameter, name, state_json in db.execute(
                "SELECT p.id,p.reach,p.source,p.site,p.parameter,p.name,b.state FROM points p "
                "JOIN baseline_snapshots b ON p.id=b.point WHERE b.cycle=? AND b.kind=? "
                "AND p.parameter IN ('water_temperature','salinity') AND p.relation IS NULL ORDER BY p.id",
                (CYCLE, kind)):
            if not ((kind == "live" and reach == "bay") or
                    (kind == "live:ours" and reach == "delta" and source == "ndbc" and site in ("FFFC1", "RYEC1"))):
                continue
            key = score.Site(reach, source, site, name, parameter, "gauge")
            label = "/".join([source, site, parameter])
            assert label not in fields
            issued = db.execute(
                "SELECT t,value FROM predictions WHERE point=? AND cycle=? AND kind=? AND t>=? AND t<=? ORDER BY t",
                (pid, CYCLE, kind, START, PUB + 14 * DAY)).fetchall()
            if not issued:
                continue
            targets = np.asarray([r[0] for r in issued], dtype=np.int64)
            state = json.loads(state_json)
            hold = baseline_archive.predict(state, int(targets[0]), PUB)[0]
            earlier, receipt = previous(db, key, kind)
            captured = inherit.unpack(state, PUB, PUB+1, score.BANDS[parameter][1])
            if reach == "bay":
                anchor, values, _ = tail.issued(db, key, score.Offer(PUB, CYCLE, (), []), last)
                source_tail = tail.extend(values, np.maximum(0, targets-anchor)/3600.)[:, -1]
            else:
                # Only evaluate the purely local tide. It is independent of any source
                # six hours after the anchor, hence use a reference before the cycle.
                anchor, values = CYCLE - DAY, np.zeros(26)
            local, supplement = [inherit.corrections(*h, CYCLE, anchor, values, np.maximum(targets, anchor))
                                 for h in (earlier, captured)]
            track = []
            for i, (t, v) in enumerate(issued):
                assert t <= PUB + 14*DAY and math.isfinite(v)
                row = dict(t=t, issued=v, hold=hold)
                extension = reach == "delta" or t > last
                if local is not None:
                    row["earlierLocal"] = local[i, 2] if extension else v
                if supplement is not None:
                    row["atPublication"] = supplement[i, 2] if extension else v
                if reach == "bay":
                    row["source"] = source_tail[i] if extension else v
                    if local is not None:
                        row["blend"] = local[i, -1] if extension else v
                track.append({k: val for k, val in row.items() if val is not None})
            fields[label] = dict(source=source, site=site, quantity=parameter, reach=reach, forecasts=track)
            receipts[label] = dict(n=len(track), first=int(targets[0]), last=int(targets[-1]),
                                   methods=sorted(set(track[0])-{"t"}), earlier=receipt,
                                   atPublication=state["history_sha256"], digest=sha(encoded(fields[label])))
    return fields, receipts


def main(store, dest):
    with closing(score.contest._read_only(store / "ledger/sf-bay-delta.sqlite")) as db:
        fields, receipts = calculate(db)
    assert all("ndbc/"+site+"/salinity" in fields for site in ("SCQC1", "FFFC1", "RYEC1"))
    body = encoded(fields)
    code = [Path(__file__), Path(inherit.__file__), Path(tail.__file__), Path(tail.memory.__file__),
            Path(__file__).with_name("plan.md")]
    inputs = {str(p.resolve().relative_to(ROOT)): sha(p.read_bytes()) for p in code}
    stamp = int(time.time())
    receipt = dict(cycle=CYCLE, published=PUB, start=START, stop=STOP,
                   methods=METHODS, code=inputs, sha256=sha(body), series=receipts)
    if dest.exists():
        original = json.loads((dest / "receipt.json").read_bytes())
        assert PUB < original.pop("sealed") < START
        assert original == json.loads(encoded(receipt))
        assert body == (dest / "forecasts.json").read_bytes()
        print("Verified without writing", receipt["sha256"])
        return
    assert PUB < stamp < START
    receipt["sealed"] = stamp
    os.umask(0o077)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        d = Path(tmp)/"new"
        d.mkdir()
        for name, contents in [("forecasts.json", body), ("receipt.json", encoded(receipt))]:
            p = d / name
            p.write_bytes(contents)
            p.chmod(0o400)
        assert time.time() < START and not dest.exists()
        d.rename(dest)
    print(score.stamp(stamp), len(fields), receipt["sha256"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
