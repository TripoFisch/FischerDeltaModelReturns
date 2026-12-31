"""Recompute the archived daily report and audit the twice-daily alternative."""
from collections import defaultdict
from contextlib import closing
import csv
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

from fdmr_runner import contest
from halfday import DAY, HALF, complete, loader, summarize
from forecast_evidence_20261231 import delta

END = 1798675200
ROOT = Path(__file__).resolve().parent.parent


def verify(groups, table):
    """Count each selected start once per station per day, including repeated readings."""
    audits = []
    issues = {}
    for line in table:
        day, mode, reach, source, site, parameter, field, unit = line[:8]
        records = groups[tuple(line[:8])]
        if mode != "DSM2":
            continue
        key = (source, site, parameter)
        slots = {(v[4]//HALF,v[4],v[0]) for v in records}
        assert len({s[0] for s in slots}) == len(slots) == line[10]
        assert issues.setdefault(key, slots)==slots
        assert all(issued <= pub <= END-14*DAY for _, pub, issued in slots)
        assert line[8] == len(records)
        assert line[9] == len({v[1] for v in records})
        assert {a[0] for a in line[15]} == {s[2] for s in slots}
        for j in (2,3):
            calc = math.sqrt(sum(v[j]**2 for v in records)/len(records))
            assert math.isclose(calc, line[j+9], abs_tol=1e-12)
        audits.append(dict(day=day, source=source, site=site, parameter=parameter, starts=len(slots),
                           dates=len({p//DAY for _,p,_ in slots}), observations=line[9],
                           pairs=len(records), starts_utc=" | ".join(delta.utc(p) for _,p,_ in sorted(slots))))
    return audits


def save_csv(file, rows):
    with file.open("x", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(store, dest):
    h = loader(ROOT, END)
    rows = defaultdict(list)

    def audit(cycles, matches, excluded):
        h.collect(rows, delta.AREA, matches)
        return []

    ledger = store/"ledger"/(delta.AREA+".sqlite")
    with patch.object(contest, "_variant_comparisons", audit):
        contest.build(ledger, store/"fdmr.sqlite", END)
    rows = {key:g for key,g in rows.items() if key[2]=="delta" and key[5] in delta.PARAMETERS}
    original = list(h.summarize(h.full_periods(rows), complete=True))
    with closing(contest._read_only(ledger)) as db:
        original_names = delta.metadata(db, original)
    previous = delta.prepare(original, original_names, END)[0]
    # The earlier report predates names and the fifth cell. The archived
    # station CSV identifies each comparator by its exact provider and code.
    from copy import deepcopy
    old = deepcopy(previous)
    with (ROOT/"forecast_evidence_20261231"/"stations.csv").open(encoding="utf-8-sig") as f:
        cells = {(r["quantity"], r["site_id"], int(r["day"])):r for r in csv.DictReader(f)}
    for card in old["regions"][delta.AREA]:
        labels = card.pop("names")
        quantity = delta.PARAMETERS[card["parameter"]][1]
        for site, series in card["sites"].items():
            source = next(r[3] for r in original if r[1]=="DSM2" and r[4]==site and r[5]==card["parameter"])
            for day, sample in enumerate(series, 1):
                row = cells[quantity, site, day]
                assert float(row["DSM2_comparator_rmse"]) == sample.pop()
                assert labels[site] and row["station"] and source == row["source"]
    assert old == json.loads((ROOT/"forecast_evidence_20261231"/"delta.json").read_bytes())
    assert sum(r[8] for r in original if r[1]=="DSM2") == 28209
    groups = complete(rows, h.START, END)
    updated = list(summarize(h, groups))
    with closing(contest._read_only(ledger)) as db:
        names = delta.metadata(db, updated)
    observations = verify(groups, updated)
    payload, daily, stations = delta.prepare(updated, names, END)
    dest.mkdir()
    save_csv(dest/"audit.csv", observations)
    save_csv(dest/"daily.csv", daily)
    save_csv(dest/"stations.csv", stations)
    (dest/"comparison.json").write_text(json.dumps(payload, separators=(",",":"), allow_nan=False,
                                                   ensure_ascii=False)+"\n")
    for cards in (previous, payload):
        group = cards["regions"][delta.AREA]
        print(sum(d["pairs"] for card in group for d in card["days"]))
        for card in group:
            print(card["parameter"], [card["days"][i]["DSM2"] for i in (0,13)])


if __name__=="__main__":
    run(*map(Path, sys.argv[1:]))
