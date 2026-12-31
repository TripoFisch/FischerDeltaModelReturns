"""Show supported starts separately and preserve the all-station score."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import tempfile

from assess import save, scope
from verify import evaluate


def evaluate_support(base, obs, path):
    active = []
    counts = Counter()
    with tempfile.TemporaryDirectory() as d:
        for name in ("transit","stable","tidal"):
            raw = Path(d)/(name+".jsonl")
            output = Path(d)/name
            with raw.open("x") as f:
                for line in base.read_text().splitlines():
                    row=json.loads(line)
                    area=scope(row)
                    counts[area+" starts"]+=int(name=="transit")
                    if name in row["supported"]:
                        counts[area+" "+name]+=1
                        f.write(line+"\n")
            if raw.stat().st_size:
                evaluate(raw,obs,output)
                with (output/"summary.csv").open() as f:
                    for row in csv.DictReader(f):
                        if row["model"] in (name,"hold","DSM2","issued"):
                            active.append(dict(subset=name,**row))
    save(path/"eligible.csv",active)
    (path/"availability.json").write_text(json.dumps(dict(counts),indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("forecast",type=Path)
    p.add_argument("observations",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    evaluate_support(a.forecast,a.observations,a.output)
