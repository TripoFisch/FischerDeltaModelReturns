"""Label scored Delta forecast starts with the release recorded at publication."""

import argparse
import json
import re
import sys
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from fdmr_runner import contest, ledger

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from delta_halfday_20261231.publish_halfday import report

FORMAT = "%Y-%m-%dT%H:%M:%SZ"


def editions(db, starts):
    """Keep a release private unless the publication identifies exactly one run."""
    if not starts:
        return {}
    stamps = {
        int(datetime.strptime(s, FORMAT).replace(tzinfo=UTC).timestamp()): s
        for s in starts
    }
    receipts = {}
    for published, cycle, recorded, raw in db.execute(
        "SELECT published,cycle,recorded,made FROM publication_receipts JOIN cycles USING(cycle,kind) "
        "WHERE kind='live:ours' AND published BETWEEN ? AND ? ORDER BY published,cycle",
        (min(stamps), max(stamps)),
    ):
        if published not in stamps:
            continue
        if published in receipts or not cycle <= recorded <= published:
            receipts[published] = None
            continue
        meta = ledger._made(raw) or {}
        value = meta.get("release")
        if (
            meta.get("version") != "ours"
            or not isinstance(value, str)
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", value)
        ):
            value = None
        receipts[published] = value
    return {stamps[t]: label for t, label in receipts.items() if label is not None}


def labelled_report(store, cutoff):
    data = report(store, cutoff)
    starts = {s for card in data["regions"]["sf-bay-delta"] for s in card["startsUTC"]}
    with closing(contest._read_only(store / "ledger/sf-bay-delta.sqlite")) as db:
        data["releaseByStart"] = editions(db, starts)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--as-of", required=True)
    opt = parser.parse_args()
    cutoff = datetime.strptime(opt.as_of, "%Y-%m-%dT%H:00:00Z").replace(
        tzinfo=UTC
    )
    if cutoff.hour not in (0, 12) or cutoff > datetime.now(UTC):
        parser.error("use a completed UTC half day")
    data = labelled_report(opt.store, int(cutoff.timestamp()))
    opt.output.mkdir()
    with (opt.output / "sturgeon-dsm2.json").open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
