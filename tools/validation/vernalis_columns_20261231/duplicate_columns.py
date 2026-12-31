"""Audit duplicate QINE identifiers independently of the verification observations."""
from collections import Counter
import argparse
import csv
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile

from fdmr_adapters.cnrfc import issue_time
from fdmr_adapters.units import KCFS,iso_utc
from pairs import ARCHIVE,digest


def audit(rows,issued):
    head,labels=next(rows),next(rows)
    columns=[i for i,s in enumerate(zip(head,labels,strict=True)) if s==("VNSC1","QINE")]
    previous=None
    result=Counter()
    largest=0.
    values={}
    for fields in rows:
        if not fields or not fields[0].strip():
            continue
        t=iso_utc(fields[0])
        if t%3600 or (previous is not None and t-previous!=3600):
            raise ValueError("Invalid native clock")
        previous=t
        present=[float(fields[i])*KCFS for i in columns if i<len(fields) and fields[i].strip()]
        assert all(math.isfinite(x) for x in present)
        if not present:
            outcome="none"
        elif len(present)!=len(columns):
            outcome="partial"
        elif len(set(present))==1:
            outcome="identical"
            values[t]=present[0]
        else:
            outcome="different"
            largest=max(largest,max(present)-min(present))
        result[("past_" if t<=issued else "future_")+outcome]+=1
    clear=len(columns)==2 and bool(values) and all(result[k]==0 for k in
           ("past_partial","future_partial","past_different","future_different"))
    stats={part+"_"+status:result[part+"_"+status] for part in ("past","future")
           for status in ("none","partial","identical","different")}
    return dict(columns=len(columns),coherent=clear,largest_gap_m3_s=largest,**stats),values if clear else {}


def all_files(root,receipt):
    manifest=root/"files.json"
    assert digest(manifest)==ARCHIVE
    used={r["zip_sha256"] for r in json.loads(receipt.read_text())["runs"].values()}
    report=[]
    common={}
    for name,info in sorted(json.loads(manifest.read_text()).items()):
        path=root/name
        if path.parent.name!="SanJoaquin":
            continue
        sha=digest(path)
        assert path.stat().st_mtime_ns==info["mtime_ns"] and path.stat().st_size==info["bytes"] and sha==info["sha256"]
        issued=issue_time(path.stem)
        with ZipFile(path) as archive:
            assert archive.namelist()==[path.stem+"_SanJoaquin_csv_export.csv"]
            with archive.open(archive.namelist()[0]) as f:
                result,values=audit(csv.reader(io.TextIOWrapper(f,encoding="utf8",errors="replace")),issued)
        if sha in used and result["coherent"]:
            common[sha]=values
        report.append(dict(tag=path.stem,sha256=sha,used=sha in used,**result))
    assert used=={r["sha256"] for r in report if r["used"]}
    return report,common if set(common)==used else {}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("archive","receipt","destination"):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    result,available=all_files(args.archive,args.receipt)
    args.destination.mkdir()
    with (args.destination/"columns.csv").open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=result[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    print(len(result),len(available),Counter((r["used"],r["coherent"]) for r in result))


if __name__=="__main__":
    main()
