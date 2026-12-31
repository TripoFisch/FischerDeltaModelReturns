"""Explain why an on-time transfer can still lack an eligible measurement."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sqlite3

from checkpoint import read, check, digest


def ages(root, snapshot, out):
    record = read(snapshot)
    source = root/"monitor-0715/fdmr.sqlite"
    check(digest(source) == record["monitor"]["sha256"], "monitor")
    with sqlite3.connect(source.resolve().as_uri()+"?mode=ro&immutable=1", uri=True) as db:
        t, acquired, future = db.execute(
            "select max(t), max(fetched_at), sum(t>?) from series join obs on series.id=series_id "
            "where source='cdec' and parameter='specific_conductance'", (1798696800,)).fetchone()
    network = root/"delta-independent-observations"/record["checkpoint"]["delta"]/"sources.json"
    link = read(network)["store"]
    check(link["snapshot"] == record["monitor"]["sha256"], "independent comparison monitor")
    support = [entry["native"]["readings"] for entry in record["delta"]["sites"].values()]
    summary = dict(checkpoint=digest(snapshot), latest_observation=t, last_receipt=acquired, after_cutoff=future,
                   captured=link, paired_sites=sum(n > 0 for n in support), paired_readings=sum(support))
    with out.open("x") as file:
        json.dump(summary, file, sort_keys=True, indent=2)
        file.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root","snapshot","out"):
        p.add_argument(name, type=Path)
    ages(**vars(p.parse_args()))
