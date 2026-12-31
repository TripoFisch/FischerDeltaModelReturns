"""Reproduce the existing multiboundary endpoint before extending the tidal clock."""
from contextlib import closing
from pathlib import Path
import sys
import json
import tomllib
import hashlib

from fdmr_store import Store
from fdmr_runner import network_run

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"tidal_field_precision_20261231"))
import precision

extension = precision.trial.extension
prior = extension.window


def guarded(stages,series,now,*,harmonic,limit=15*extension.DAY):
    if not harmonic:
        return prior(stages,series,now,harmonic=False,limit=limit)
    primary,q = network_run.sea_forecast(stages[0])
    first = series(primary["source"],primary["site"],q,now,now+2*extension.DAY)
    if not first:
        raise ValueError("Missing primary provider")
    cutoff = first[-1][0]//extension.STEP*extension.STEP
    targets = set()
    for s in stages:
        donor,field = network_run.sea_forecast(s)
        if field=="water_level_forecast":
            targets.add((donor["source"],donor["site"],field))
    holds = {}
    for key in sorted(targets):
        values = series(*key,now,now+limit+3600)
        if not values:
            raise ValueError("Missing provider")
        t,v = values[-1]
        if cutoff-t > 6*3600:
            raise ValueError("Unsupported lead")
        if cutoff>t:
            holds[key] = (cutoff,v)
    def preserved(source,site,field,start,end):
        key = (source,site,field)
        rows = series(*key,start,end)
        if key in holds and start <= holds[key][0] <= end:
            rows = rows+[holds[key]]
        return rows
    end,read,notes = prior(stages,preserved,now,harmonic=True,limit=limit)
    for key,(t,_) in holds.items():
        notes.append(f"{key[1]} retains its last forecast through the primary station's earlier endpoint at {t}.")
    return end,read,notes


def compare_inputs(root):
    summary = {}
    with closing(Store(root/"fdmr.sqlite")) as store:
        for p in sorted((HERE.parents[2]/"regions").glob("*/tidal.toml")):
            region = p.parent.name
            cfg = tomllib.loads(p.read_text())
            stages = [j["stage"] for j in cfg["junctions"] if "stage" in j]
            now = store.latest(stages[0]["source"],stages[0]["site"],"water_level")[0]//900*900
            sets=[]
            for fn in [prior,guarded]:
                end,read,notes = fn(stages,network_run.store_series(store),now,
                                    harmonic=region in ("rhine-meuse","venice-lagoon"))
                checks = {}
                for s in stages:
                    src,q = network_run.sea_forecast(s)
                    rows = read(src["source"],src["site"],q,now, end+3600)
                    checks[src["site"]] = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
                sets.append(dict(end=end,hashes=checks))
            assert sets[0]["end"]==sets[1]["end"]
            changed=[k for k,v in sets[0]["hashes"].items() if sets[1]["hashes"][k]!=v]
            summary[region] = dict(changed=changed,inputs=sets)
    return summary


if __name__=="__main__":
    root = Path(sys.argv[1])
    rows = compare_inputs(root)
    print({k:v["changed"] for k,v in rows.items()})
    out = root/sys.argv[2]
    out.mkdir()
    (out/"inputs.json").write_text(json.dumps(rows,indent=2)+"\n")
    extension.window = guarded
    for region,r in rows.items():
        if r["changed"]:
            precision.main(root,region,sys.argv[2])
