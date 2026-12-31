"""Build every candidate without access to the station verification store."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from predict import UNITS, read_cycle, reference
from salinit import history, propose

PARAMS = ("specific_conductance", "salinity")
END = 1798675200
START = END - 30 * 86400
CONTROL = (
    Path(__file__).resolve().parent.parent / "delta_halfday_20261231/paired-12h.json"
)
PIN = "c95855eee11a8c7520116fc102ae6be0684f93a2c5ed68669d2cbb7a467efe7e"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def controls():
    assert digest(CONTROL) == PIN
    return [
        s
        for s in json.loads(CONTROL.read_bytes())["regions"]["sf-bay-delta"]
        if s["parameter"] in PARAMS
    ]


def select(db):
    """Publish only one start per half day, before any assessment of support."""
    starts = {
        int(datetime.fromisoformat(t).timestamp())
        for s in controls()
        for t in s["startsUTC"]
    }
    assert len(starts) == 24
    cycles = {
        (issue, k): (rec, pub, ledger._made(raw))
        for issue, k, rec, pub, raw in db.execute(
            "SELECT cycle,kind,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
            "WHERE cycle>=? AND published<? AND kind in ('live','live:ours') ORDER BY published,cycle",
            (START, END - 86400),
        )
    }
    extra = set()
    for (issue, kind), (rec, pub, meta) in cycles.items():
        if kind != "live:ours" or (issue, "live") not in cycles:
            continue
        raw, when, ref = cycles[issue, "live"]
        if not (
            meta
            and ref
            and ref.get("version") == "dsm2"
            and meta.get("version") == "ours"
            and issue <= rec <= pub == when
            and issue <= raw <= pub
            and reference(meta)
            and reference(meta) == reference(ref)
        ):
            continue
        if pub in starts:
            block = "full"
            starts.remove(pub)
        elif 1798070400 <= pub < 1798588800 and pub // 43200 not in extra:
            block = "late" if pub < 1798416000 else "latest"
            extra.add(pub // 43200)
        else:
            continue
        yield issue, rec, pub, meta.get("release"), block
    assert not starts


def prepare(db):
    wanted = {(s["parameter"], site) for s in controls() for site in s["sites"]}
    assert len(wanted) == 25
    points = {
        pid: (reach, source, site, param, field)
        for pid, reach, source, site, param, field in db.execute(
            "SELECT id,reach,source,site,parameter,field FROM points WHERE reach='delta' AND relation IS NULL"
        )
        if (param, site) in wanted
    }
    for issue, rec, pub, release, block in select(db):
        values = read_cycle(db, issue, "live:ours", points)
        rivals = read_cycle(db, issue, "live", points)
        offered = set()
        for loc, data in sorted(values.items()):
            _, source, site, param, field = loc
            if not data.get(issue):
                continue
            pid = data[issue][0]
            pairs = rivals.get(loc, {})
            targets = [
                t
                for t in sorted(data)
                if issue <= t <= pub + 14 * 86400
                and data[t]
                and data[t][0] == pid
                and pairs.get(t)
            ]
            if len(targets) < 2 or targets[0] != issue or targets[-1] <= pub:
                continue
            assert (param, site) not in offered
            offered.add((param, site))
            ts, x, restored = history(
                db, issue, rec, (site, source, param, pid), UNITS[param]
            )
            h = (np.asarray(targets) - issue) / 3600.0
            model = np.array([data[t][1] for t in targets])
            reason, curves = propose(ts, x, issue, h, model)
            yield {
                "source": source,
                "site": site,
                "param": param,
                "field": field,
                "block": block,
                "release": release,
                "issue": issue,
                "pub": pub,
                "recovered": restored,
                "samples": len(ts),
                "age": issue - int(ts[-1]) if len(ts) else None,
                "status": reason,
                "targets": targets,
                "forecast": {
                    "issued": model.tolist(),
                    "DSM2": [pairs[t][1] for t in targets],
                    **{k: v.tolist() for k, v in curves.items()},
                },
            }
        if block == "full":
            assert offered == wanted, (issue, wanted - offered)


def dump(path, rows):
    with path.open("x") as f:
        for r in rows:
            f.write(
                json.dumps(
                    r, ensure_ascii=False, separators=(",", ":"), allow_nan=False
                )
                + "\n"
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("destination", type=Path)
    args = p.parse_args()
    with closing(contest._read_only(args.ledger)) as db:
        rows = list(prepare(db))
    audit = [
        {k: v for k, v in r.items() if k not in ("forecast", "targets")} for r in rows
    ]
    counts = defaultdict(Counter)
    for r in audit:
        counts[r["block"] + " " + r["param"]][r["status"]] += 1
    assert len([r for r in audit if r["block"] == "full"]) == 600
    dest = args.destination
    dest.mkdir()
    dump(dest / "forecast.jsonl", rows)
    dump(dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(dest / "forecast.jsonl"),
        "coverage": digest(dest / "coverage.jsonl"),
        "reference": PIN,
        "counts": counts,
    }
    (dest / "seal.json").write_text(json.dumps(seal, sort_keys=True, indent=2) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
