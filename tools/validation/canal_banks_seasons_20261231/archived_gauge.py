"""Append only HBP hourly readings for the six registered archives after sealing."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import time

import numpy as np

from seasonal import CASES, HERE, read, sha
from fdmr_adapters import cdec
from measurements import SENSORS, check, digest, get, save
from pump_archive import BANDS, SITES, metadata, url

SITE="HBP"


def issue(base):
    lock=read(HERE/"sealed.json")
    check(sha(HERE/"sealed.json")==sha(base/"sealed.json"),"different archive")
    check(sorted(lock["cases"])==sorted(CASES),"different population")
    for key,record in lock["cases"].items():
        check(record["key"]==key and sha(base/(key+".npz"))==record["arrays"] and
              sha(HERE/"seasonal.py")==record["code"],"changed forecast")
    return lock


def capture(base,archive):
    proof=issue(base)
    archive.mkdir(mode=0o700,exist_ok=False)
    raw,header=get(metadata(SITE))
    check(all(f"{v:.6f}".encode() in raw for v in SITES[SITE][:2]),"wrong station")
    with (archive/"HBP.html.gz").open("xb") as f:
        f.write(gzip.compress(raw,mtime=0))
    receipts={}
    for key in CASES:
        source=proof["cases"][key]["source"]
        first,last=source["issue"]+3600,source["end"]
        data,meta=get(url(SITE,first,last))
        check(last<proof["locked_at"]<=meta["acquired"],"wrong sequence")
        rows=[r for r in json.loads(data) if first<=cdec.to_utc(r["date"])<=last]
        path=archive/(key+".json")
        save(path,rows)
        receipts[key]=dict(first=first,last=last,source=meta,rows=len(rows),stored=sha(path))
        print(key,len(rows))
    summary=dict(station=SITE,header=header,seal=sha(base/"sealed.json"),collector=sha(Path(__file__)),
                 records=receipts,saved_at=int(np.ceil(time.time())))
    save(archive/"sources.json",summary)


def measured(base,archive):
    proof=issue(base)
    record=read(archive/"sources.json")
    raw=gzip.decompress((archive/"HBP.html.gz").read_bytes())
    check(record["header"]["url"]==metadata(SITE) and digest(raw)==record["header"]["sha256"] and
          all(f"{v:.6f}".encode() in raw for v in SITES[SITE][:2]),"invalid site")
    check(record["collector"]==sha(Path(__file__)) and record["seal"]==sha(base/"sealed.json"),
          "inconsistent archive")
    for key in CASES:
        receipt=record["records"][key]
        source=proof["cases"][key]["source"]
        first,last=source["issue"]+3600,source["end"]
        check(receipt["source"]["url"]==url(SITE,first,last) and
              proof["locked_at"]<=receipt["source"]["acquired"]<=record["saved_at"],"invalid query")
        path=archive/(key+".json")
        check(sha(path)==receipt["stored"],"revised input")
        clock=np.arange(first,last+1,3600)
        seen=set()
        counts={name:Counter() for name in BANDS}
        values={name:np.full(len(clock),np.nan) for name in BANDS}
        for row in read(path):
            t=cdec.to_utc(row["date"])
            name=SENSORS[row["SENSOR_NUM"]]
            lo,hi,unit=BANDS[name]
            check(first<=t<=last and t%3600==0 and (t,name) not in seen and row["units"]==unit
                  and row["stationId"]==SITE and row["durCode"]=="H","invalid series")
            seen.add((t,name))
            value=row["value"]
            if row.get("dataFlag") and row["dataFlag"].strip():
                counts[name]["flag"]+=1
            elif value is None or not np.isfinite(value) or not lo<=value<=hi:
                counts[name]["range"]+=1
            elif not row.get("obsDate") or cdec.to_utc(row["obsDate"])!=t:
                counts[name]["time"]+=1
            else:
                values[name][(t-first)//3600]=value
                counts[name]["used"]+=1
        for k in counts:
            counts[k]["missing"]=len(clock)-sum(counts[k].values())
        yield key,clock,values,counts


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sealed_run",type=Path)
    p.add_argument("new_archive",type=Path)
    options=p.parse_args()
    capture(options.sealed_run,options.new_archive)
