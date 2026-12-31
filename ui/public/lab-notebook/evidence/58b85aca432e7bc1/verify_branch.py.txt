"""Verify only eligible points of the separately locked branch study."""
import argparse
import csv
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lock_branch import check_sources,gate
from verify_forward import HALF,table,measurements


def validate(folder,digest,through):
    receipt = gate.read(folder/"receipt.json")
    gate.require(receipt["type"]=="prospective-branch","Wrong lock type")
    path = folder/"predictions.json"
    gate.require(gate.sha(path.read_bytes())==digest==receipt["sha256"],"Forecast changed")
    body = gate.read(path)
    registered = check_sources()
    gate.require(body["source_registration"]==gate.sha(gate.encode(registered))
                 and receipt["source"]==registered,"Registration mismatch")
    for key in ("previous_lock","previous_digest","issue","published"):
        gate.require(body[key]==receipt[key],"Earlier reference changed")
    sealed = receipt["locked"]
    start = receipt["published"]
    gate.require(gate.FIRST<=start<gate.LAST and start<=receipt["previous_lock"]<=sealed<gate.STOP,
                 "Invalid lock clocks")
    gate.require(receipt["preissue"]["sealed"]<=receipt["issue"]<=start,"Invalid source clock")
    gate.require(max(sealed+1,start+HALF)<=through<=time.time(),"Immature cutoff")
    return body,sealed


def report(rows):
    index = {(r["panel"],r["window"],r["method"]):r for r in rows if r["usable"]}
    for panel,window,method in (("private","day1","hold"),("private","day1","change"),
                                ("published","day1","published"),("private","days2_7","change"),
                                ("private","days8_14","change"),("private","all14","change"),
                                ("private","all14","join"),("private","all14","hold")):
        base = index.get((panel,window,method))
        trial = index.get((panel,window,"branch"))
        if not base or not trial:
            state = "pending or insufficient"
        elif window=="day1":
            if panel=="private":
                passed = trial["rmse"]<=.99*base["rmse"] and trial["mae"]<base["mae"]
            else:
                passed = all(trial[k]<=base[k] for k in ("rmse","mae"))
            state = "pass" if passed else "fail"
        else:
            passed = trial["rmse"]<=1.05*base["rmse"] if method=="change" else trial["rmse"]<base["rmse"]
            state = "pass" if passed else "fail"
        yield panel,window,method,state


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("digest")
    p.add_argument("observations",type=Path)
    p.add_argument("through",type=int)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    body,stamp = validate(args.folder,args.digest,args.through)
    with closing(sqlite3.connect(args.observations.resolve().as_uri()+"?mode=ro",uri=True,timeout=.5)) as db:
        observations={"FSB":measurements(db,"FSB",stamp,args.through),"GRL":{}}
    rows = [r for r in table(body,stamp,args.through,observations) if r["station"]=="FSB"]
    gate.require(rows,"No elapsed targets")
    with args.output.open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for r in report(rows):
        print(*r)


if __name__=="__main__":
    main()
