"""Seal a companion forecast only after reproducing the first, unchanged lock."""
import argparse
import os
from pathlib import Path
import sqlite3
from contextlib import closing
import sys
import time

HERE = Path(__file__).resolve().parent
TRANSIT = HERE.parent/"feather_transit_20261231"
sys.path.insert(0,str(HERE.parent/"feather_forward_20261231"))
sys.path.insert(0,str(TRANSIT))

import freeze as gate
from transit import simulate


def fingerprints():
    linked = gate.source_hashes()
    for file in (TRANSIT/"transit.py",TRANSIT/"plan.md",HERE/"plan.md",HERE/"lock_branch.py",HERE/"verify_branch.py"):
        linked[str(file.relative_to(gate.ROOT))] = gate.sha(file.read_bytes())
    return linked


def check_sources():
    actual = fingerprints()
    gate.require(actual==gate.read(HERE/"registered.json")["source"],"Source differs from registration")
    return actual


def predecessor(folder, rehearsal):
    receipt = gate.read(folder/"receipt.json")
    gate.require(receipt["type"]==("rehearsal" if rehearsal else "prospective"),"Invalid earlier lock type")
    blob = (folder/"predictions.json").read_bytes()
    gate.require(gate.sha(blob)==receipt["sha256"] and receipt["source"]==gate.source_hashes(),
                 "Earlier lock digest mismatch")
    if not rehearsal:
        gate.require(gate.FIRST<=receipt["published"]<=receipt["locked"]<=time.time()<gate.STOP,
                     "Invalid earlier clock")
    return receipt,blob


def build(issue,preissue,first,rehearsal=False):
    registered = check_sources()
    previous,blob = predecessor(first,rehearsal)
    body,receipt = gate.build(issue,preissue,rehearsal)
    gate.require(blob==gate.encode(body),"Recalculation differs from original launch")
    gate.require(all(receipt[k]==previous[k] for k in receipt),"Publication or original inputs changed")
    path,report = gate.verify_publication(issue,rehearsal)
    pre,guidance,tha = gate.validate_input(preissue,rehearsal)
    req = report["request"]
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True,timeout=.5)) as db:
        history,details,_,_ = gate.load_issue(db,req,guidance,pre["sealed"],rehearsal)
    gate.require(details==receipt["stations"] and pre==receipt["preissue"],"Inconsistent inputs")
    history["THA"] = tha
    import numpy as np
    controls = {k:np.asarray(v) for k,v in body["forecast"].items()}
    new,tau = simulate(req["issue"],history,gate.geometry(),guidance,controls)
    gate.require(set(new)=={"FSB_transit","FSB_branch","FSB_sparse"} and tau==receipt["diagnostics"]["tau_s"],
                 "Unexpected treatment")
    body["forecast"].update({k:v.tolist() for k,v in new.items()})
    body.update(previous_digest=previous["sha256"],previous_lock=previous["locked"],
                source_registration=gate.sha(gate.encode(registered)))
    receipt.update(source=registered,previous_digest=previous["sha256"],previous_lock=previous["locked"])
    if not rehearsal:
        receipt["type"]="prospective-branch"
    return body,receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("issue","preissue","first","output"):
        parser.add_argument(key,type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    gate.require(gate.FIRST<=time.time()<gate.STOP and args.output.name=="branch-0620",
                 "Wrong time or output")
    gate.require(args.first.name=="locked-0620" and not args.output.exists(),"Wrong first lock or duplicate")
    body,receipt=build(args.issue,args.preissue,args.first)
    gate.seal(body,receipt,args.output)


if __name__=="__main__":
    main()
