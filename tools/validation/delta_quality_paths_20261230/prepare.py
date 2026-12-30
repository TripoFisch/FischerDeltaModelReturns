"""Reconstruct only issue-limited inputs for specific open development cases."""
import hashlib
import json
from pathlib import Path
import sys

from fdmr_runner import delta
from fdmr_plugins.dsm2 import operated_quality as oq
from catalog import issue
import boundaries


def prepare(db, work, day):
    cutoff = issue(day)
    boundaries.ISSUE = cutoff
    store = boundaries.Archive(db)
    cfg = delta.load(Path("regions/sf-bay-delta"))
    start, n = cutoff - 9*86400, 24*96+1
    weather, how = delta.weather(store, cfg["temperature"], start, n, cutoff, use_forecast=False)
    missing = []
    inputs = {}
    for section in ("temperature","sediment"):
        series = {}
        for f in cfg[section]["water"]:
            try:
                if section == "temperature":
                    v, _ = delta.carried_on(store, f, start, n, cutoff, use_river_forecasts=False)
                else:
                    v, _ = delta.ssc_series(store, f, start, n, cutoff)
            except ValueError as e:
                missing.append([section, f["name"], str(e)])
            else:
                series[f["name"]] = v
        inputs[section] = series if len(series) == len(cfg[section]["water"]) else None
    oq.write_inputs(work, start, cutoff, weather, inputs["temperature"], inputs["sediment"])
    receipt = dict(issue=cutoff, latest=store.latest, retrieved_later=store.retrieved_later, missing=missing,
                   weather=how, sha256=hashlib.sha256((work/oq.INPUT).read_bytes()).hexdigest())
    print(day,missing,flush=True)
    (work/"receipt.json").write_text(json.dumps(receipt,indent=2)+'\n')


if __name__ == "__main__":
    archive = Path(sys.argv[1])
    with archive.open('rb') as stream:
        expected = json.loads(Path("tools/validation/delta_heat_mud_20261230/results.json").read_bytes())
        assert hashlib.file_digest(stream,"sha256").hexdigest() == expected["inputs"]["gauges_sha256"]
    for day in sys.argv[3:]:
        prepare(archive,Path(sys.argv[2])/day,day)
