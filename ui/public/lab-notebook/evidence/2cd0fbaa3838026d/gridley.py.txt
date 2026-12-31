"""Verify the unchanged Gridley paths against each source on its own native clock."""
from contextlib import closing
from collections import defaultdict
import argparse
import csv
import json
from pathlib import Path
from statistics import median

import numpy as np
from assess_route import reference
from evaluate import panels, summary
from fdmr_runner import contest
from replay import H, digest


def compare(folder, db, tracks):
    specs = json.loads((folder/"receipt.json").read_text())
    threshold = median(r["variability"] for r in specs.values())
    releases = {r["issue"]:dict(zip(r["targets"],r["forecast"]["issued"],strict=True))
                for line in tracks.read_text().splitlines()
                if (r:=json.loads(line))["site"]=="GRL" and r["param"]=="discharge"}
    groups = defaultdict(list)
    for identifier, meta in specs.items():
        f = folder/(identifier+".npz")
        assert digest(f) == meta["sha256"]
        with np.load(f,allow_pickle=False) as packet:
            issue, t = int(identifier), packet["times"]
            assert t[0] == issue+900 and len(t)==1344 and meta["provider_end"]%H==0
            obs = reference(db, "GRL", t)
            for key, eligible in panels(meta,t,obs,threshold):
                # The limits in this study belong to the outlet only.
                if key not in ("day1","full"):
                    continue
                for group in ("all","published","agency"):
                    models = {s[4:]:packet[s] for s in packet.files
                              if s.startswith("GRL_") and s!="GRL_provider"}
                    use = eligible.copy()
                    if group=="agency":
                        # Exact hourly guidance only, no extrapolation or interpolation.
                        use &= (t % H == 0) & (t <= meta["provider_end"])
                        models["provider"] = packet["GRL_provider"]
                    elif group=="published":
                        path = np.array([releases[issue].get(int(epoch),np.nan) for epoch in t])
                        use &= np.isfinite(path)
                        models["issued"] = path
                    if use.any():
                        label = "covered_part_of_full" if key=="full" and group!="all" else key
                        groups[label,group].append((issue,t[use],{k:v[use]-obs[use] for k,v in models.items()}))
    return [r for r in summary(groups) if r["start"]=="pooled"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("folder","store","tracks"):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        rows = compare(args.folder, db, args.tracks)
    with (args.folder/"gridley.csv").open("x",newline="") as f:
        out=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


if __name__=="__main__":
    main()
