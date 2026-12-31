"""Build unseen target trajectories from the same previous snapshots as feather_arrival."""
from contextlib import closing
import argparse
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from replay import december, digest, geometry
from transit import simulate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("pairs","agency","tracks","offset","ledger","observations","control","destination"):
        p.add_argument(key,type=Path)
    args = p.parse_args()
    args.destination.mkdir()
    prior = json.loads((args.control/"receipt.json").read_text())
    geom = geometry()
    output = {}
    with closing(contest._read_only(args.ledger.resolve())) as db, closing(
            contest._read_only(args.observations.resolve())) as store:
        for trial in december(args,db,store):
            issue = trial["day"]
            meta = prior[str(issue)]
            path = args.control/(str(issue)+".npz")
            assert meta["publication"]==trial["pub"] and digest(path)==meta["sha256"]
            with np.load(path,allow_pickle=False) as packet:
                updated,tau = simulate(issue,trial["records"],geom,trial["guidance"],packet)
                assert tau==meta["info"]["tau_s"]
                assert "times" in packet.files and len(packet.files)==13
                dest = args.destination/path.name
                np.savez(dest,**packet,**updated)
                output[str(issue)] = dict(meta,previous=meta["sha256"],sha256=digest(dest))
    assert len(output)==len(prior)==26
    (args.destination/"receipt.json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")
    intervals = [x["info"]["tau_s"]/3600 for x in output.values()]
    print("Reproduced early pulse for",len(output),"starts. Travel hours",min(intervals),max(intervals))


if __name__=="__main__":
    main()
