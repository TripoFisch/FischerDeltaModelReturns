"""Compare the two-arm research replay on exact native provider hours only."""
import argparse
import csv
from collections import defaultdict
from contextlib import closing
from pathlib import Path
import json

import numpy as np
from duplicate_columns import all_files
from fdmr_runner import contest
from generate import site_id
from evaluate import summary
from pairs import digest
from predict import END,DAY
from replay import H


def compare(folder,archive,db):
    catalog=folder/"receipt.json"
    audit,coherent=all_files(archive,catalog)
    if not coherent:
        raise ValueError("Conflicting Vernalis product")
    issues=json.loads(catalog.read_text())["runs"]
    grouped=defaultdict(list)
    support=[]
    site=site_id(db)
    for sid,spec in issues.items():
        if "excluded" in spec:
            continue
        issue=int(sid)
        provider=coherent[spec["zip_sha256"]]
        pub=spec["publication"]
        end=max(provider)
        assert 0<=issue-spec["issued"]<2*DAY and spec["written"]<=issue<=pub<end
        packet_path=folder/(sid+".npz")
        assert digest(packet_path)==spec["sha256"]
        with np.load(packet_path,allow_pickle=False) as packet:
            t=packet["times"]
            assert end<=t[-1]
            native=(t>pub)&(t<=end)&(t%H==0)
            assert native.sum()==len([k for k in provider if k>pub])
            guidance=np.array([provider.get(int(k),np.nan) for k in t])
            assert np.isfinite(guidance[native]).all()
            observed=dict(db.execute("SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? AND value IS NOT NULL",
                                     (site,pub,min(END,end))))
            obs=np.array([observed.get(int(k),np.nan) for k in t])
            for block,cut in (("day1",pub+DAY),("issued_span",end)):
                planned=native&(t<=cut)
                verified=planned&np.isfinite(obs)
                min_count=18 if block=="day1" else .75*planned.sum()
                usable=cut<=END and verified.sum()>=min_count
                support.append(dict(issue=issue,published=pub,block=block,through=cut,
                                    eligible=int(planned.sum()),observed=int(verified.sum()),usable=bool(usable)))
                if not usable:
                    continue
                for name in ("measured","confluence"):
                    models={k[len(name)+1:]:packet[k] for k in packet.files if k.startswith(name+"_")}
                    models.update(hold=packet["hold"],cnrfc=guidance)
                    errors={k:v[verified]-obs[verified] for k,v in models.items()}
                    grouped[block,name].append((issue,t[verified],errors))
    return support,list(summary(grouped))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("folder","archive","store","destination"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        support,result=compare(args.folder,args.archive,db)
    for file,rows in (("eligible.csv",support),("outcomes.csv",result)):
        with (args.destination/file).open("x",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__=="__main__":
    main()
