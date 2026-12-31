"""Score the Delta subset of both daily publications against the matched reference."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

from fdmr_runner import contest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from delta_halfday_20261231.halfday import annotate, complete, loader, summarize  # noqa: E402
from forecast_evidence_20261231 import delta  # noqa: E402


def report(store, cutoff):
    h = loader(ROOT, cutoff)
    ledger = store/"ledger"/(delta.AREA+".sqlite")
    matched = contest.prospective_matches(ledger, store/"fdmr.sqlite", cutoff, "delta")
    rows = defaultdict(list)
    h.collect(rows, delta.AREA, matched)
    pairs = {k:v for k,v in rows.items() if k[1] in {"DSM2","hold"} and k[5] in delta.PARAMETERS}
    full = complete(pairs, h.START, cutoff)
    table = list(summarize(h, full))
    with closing(contest._read_only(ledger)) as db:
        names = delta.metadata(db, table)
    data = delta.prepare(table, names, cutoff)[0]
    clocks = {}
    for (day, mode, reach, source, site, param, field, unit), samples in full.items():
        if mode == "DSM2":
            times = {s[4] for s in samples}
            if clocks.setdefault((param,site),times) != times:
                raise ValueError("publication set changed between lead days")
    return annotate(data, clocks)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--as-of", required=True)
    args = p.parse_args()
    clock = datetime.strptime(args.as_of,"%Y-%m-%dT%H:00:00Z").replace(tzinfo=timezone.utc)
    if clock.hour not in (0,12) or clock > datetime.now(timezone.utc):
        p.error("use a completed UTC half day")
    payload = report(args.store, int(clock.timestamp()))
    args.output.mkdir()
    with (args.output/"sturgeon-dsm2.json").open("x",encoding="utf8") as f:
        json.dump(payload,f,ensure_ascii=False,allow_nan=False,separators=(",",":"))
        f.write("\n")


if __name__=="__main__":
    main()
