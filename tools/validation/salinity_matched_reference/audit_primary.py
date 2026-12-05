"""Audit primary CDEC observations without changing the scored targets or model."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlparse

import numpy as np


def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


HERE=Path(__file__).resolve().parent
run=load(HERE/"run.py","salinity_primary_matched_run")
metrics=load(HERE.parent/"salinity_attribution/metrics.py","salinity_primary_metrics")


def utc(label):
    """The declared CDEC standard-time convention; never fit a shift to scores."""
    return int(datetime.strptime(label.strip(),"%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())+8*3600


def merge_rows(chunks, station, sensor, duration):
    unique={}
    duplicate=0
    for chunk in chunks:
        for row in chunk:
            if row.get("stationId")!=station or int(row.get("SENSOR_NUM",-1))!=sensor or row.get("durCode")!=duration:
                raise ValueError("primary row station/sensor/duration differs from requested identity")
            if row.get("units","").strip().upper()!="US/CM":
                raise ValueError("unexpected primary EC unit")
            t=utc(row["date"])
            if t in unique:
                if row!=unique[t]:
                    raise ValueError("conflicting duplicate primary reading; do not choose silently")
                duplicate+=1
            unique[t]=row
    return unique,duplicate


def numeric(rows):
    """Retain flag metadata separately; exclude only absent/nonfinite/negative values."""
    result={}
    for t,row in rows.items():
        try:
            value=float(row["value"])
        except (TypeError,ValueError):
            continue
        if np.isfinite(value) and value>=0:
            result[t]=value
    return result


def series_stats(rows,start,end):
    selected={t:r for t,r in rows.items() if start<=t<=end}
    valid=numeric(selected)
    return {"raw_count":len(selected),"valid_nonnegative_count":len(valid),
        "missing_or_negative_count":len(selected)-len(valid),
        "outside_adapter_1_to_60000_count":sum(v<1 or v>60000 for v in valid.values()),
        "flag_counts":dict(Counter(str(r.get("dataFlag","")).strip() or "blank" for r in selected.values())),
        "date_obsDate_different":sum(r.get("obsDate",r["date"])!=r["date"] for r in selected.values()),
        "off_quarterhour_count":sum(t%900!=0 for t in selected),
        "first_utc":min(selected) if selected else None,"last_utc":max(selected) if selected else None}


def preceding_hour(values):
    """A declared diagnostic alternative, not an adopted interpolation rule."""
    result={}
    for t in sorted(values):
        if t%3600==0 and all(t-j*900 in values for j in range(4)):
            result[t]=sum(values[t-j*900] for j in range(4))/4
    return result


def pair(model, reference, start, end):
    times=np.array(sorted(t for t in model.keys()&reference.keys() if start<t<=end),dtype=np.int64)
    m=np.array([model[t] for t in times])
    o=np.array([reference[t] for t in times])
    result={"model_valid_in_window":sum(start<t<=end for t in model),
        "reference_valid_in_window":sum(start<t<=end for t in reference),
        "differences":metrics.errors(m,o),"exact_equal_count":int(np.sum(m==o)),
        "maximum_absolute_difference":float(np.max(abs(m-o))) if len(times) else None,
        "tidal":metrics.tidal(times,m,o)}
    if len(times):
        result["difference_percentiles"]=dict(zip(["p05","p50","p95"],np.percentile(m-o,[5,50,95]).tolist()))
    days=[]
    for day in range((end-start)//86400):
        keep=(times>start+day*86400)&(times<=start+(day+1)*86400)
        if keep.any():
            days.append({"day":day+1,"common_samples":int(keep.sum()),
                "mean_model":float(m[keep].mean()),"mean_reference":float(o[keep].mean()),
                "mean_difference":float((m-o)[keep].mean())})
    result["matched_days"]=days
    return result,times,m,o


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("primary","frozen","matched","out"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--plan",type=Path,default=HERE/"plan.json")
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    plan=json.loads(args.plan.read_text())
    manifest=json.loads((args.primary/"manifest.json").read_text())
    grouped={}
    receipts={}
    for item in manifest:
        path=args.primary/item["file"]
        if item.get("status")!=200 or run.sha(path)!=item["sha256"] or path.stat().st_size!=item["bytes"]:
            raise ValueError("primary acquisition failed or raw bytes changed")
        receipts[item["file"]]=item
        if path.suffix!=".json":
            continue
        query=parse_qs(urlparse(item["url"]).query)
        key=(query["Stations"][0],int(query["SensorNums"][0]),query["dur_code"][0])
        grouped.setdefault(key,[]).append(json.loads(path.read_text()))
    required={("MRZ",100,"H"),("MRZ",100,"E"),("MRZ",102,"E"),
              ("EMM",100,"H"),("EMM",100,"E"),("EMM",102,"H"),("EMM",102,"E")}
    if set(grouped)!=required:
        raise ValueError("primary source panel differs from the declared seven series")
    rows,values,duplicates={},{},{}
    for key,chunks in grouped.items():
        label="-".join(map(str,key))
        rows[label],duplicates[label]=merge_rows(chunks,*key)
        values[label]=numeric(rows[label])
    declaration=json.loads((args.matched/"declaration.json").read_text())
    complete=json.loads((args.matched/"complete.json").read_text())
    if complete["signature"]!=run.digest(declaration) or not complete["compatibility_passed"]:
        raise ValueError("matched extraction gates not complete")
    # These are diagnostic identities, not alternate model boundary settings.
    for station,sensor in (("MRZ",100),("EMM",100),("EMM",102)):
        values[f"{station}-{sensor}-preceding_hour_mean"]=preceding_hour(values[f"{station}-{sensor}-E"])
    db=sqlite3.connect((args.frozen/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
    frozen_emm=db.execute("SELECT o.t,o.value FROM obs o JOIN series s ON s.id=o.series_id "
        "WHERE s.source='cdec' AND s.site='EMM' AND s.parameter='specific_conductance' ORDER BY o.t").fetchall()
    values["EMM-frozen-screened"]={int(t):float(v) for t,v in frozen_emm if v is not None and np.isfinite(v) and v>=0}
    db.close()
    from fdmr_plugins.dsm2 import driver
    main=args.frozen/"run/qual_ec.inp"
    source=[r for r in driver.read(main).rows("NODE_CONCENTRATION") if r["NAME"]=="mtz" and r["VARIABLE"].lower()=="ec"]
    if len(source)!=1 or int(source[0]["NODE_NO"])!=361 or "/RSAC054/EC//1HOUR/" not in source[0]["PATH"]:
        raise ValueError("Martinez source identity changed")
    start=run.stamp("2026-08-04T08:00:00Z")
    end=run.stamp("2026-12-02T08:00:00Z")
    source_values,source_receipt=run.read_dss(args.frozen/"runtime/dsstool",source[0]["FILE"],source[0]["PATH"],start,(end-start)//3600+1)
    values["MRZ-frozen-source-H"]=dict(zip(range(start,end+1,3600),source_values))
    pairs={"MRZ_frozen_hourly_vs_primary_hourly":("MRZ-frozen-source-H","MRZ-100-H"),
        "MRZ_hourly_vs_event_same_time":("MRZ-100-H","MRZ-100-E"),
        "MRZ_hourly_vs_preceding_hour_mean":("MRZ-100-H","MRZ-100-preceding_hour_mean"),
        "MRZ_bottom_vs_standard":("MRZ-102-E","MRZ-100-E"),
        "EMM_frozen_screened_vs_primary":("EMM-frozen-screened","EMM-100-E"),
        "EMM_bottom_vs_standard":("EMM-102-E","EMM-100-E"),
        "EMM_standard_hourly_vs_event_same_time":("EMM-100-H","EMM-100-E"),
        "EMM_standard_hourly_vs_preceding_hour_mean":("EMM-100-H","EMM-100-preceding_hour_mean"),
        "EMM_bottom_hourly_vs_event_same_time":("EMM-102-H","EMM-102-E"),
        "EMM_bottom_hourly_vs_preceding_hour_mean":("EMM-102-H","EMM-102-preceding_hour_mean")}
    events={}
    support={}
    for event in plan["events"]:
        name=event["name"]
        a,b=run.stamp(event["origin"]),run.stamp(event["end"])
        comparisons={}
        for label,(first,second) in pairs.items():
            comparisons[label],t,m,o=pair(values[first],values[second],a,b)
            for suffix,array in (("times",t),("first",m),("second",o)):
                support[name+"_"+label+"_"+suffix]=array
        events[name]={"series":{key:series_stats(value,a+1,b) for key,value in rows.items()},"pairs":comparisons}
        # Confirm the existing scored observation array remains untouched and tied to the old frozen store.
        receipt=json.loads((args.matched/(name+".json")).read_text())
        if run.sha(args.matched/(name+".npz"))!=receipt["trace_sha256"]:
            raise ValueError("matched trace hash changed")
        with np.load(args.matched/(name+".npz")) as arrays:
            j=plan["stations"].index("Sacramento R at Emmaton")
            old=np.array([values["EMM-frozen-screened"].get(int(t),np.nan) for t in arrays["times"]])
            if not np.array_equal(old,arrays["observed"][:,j],equal_nan=True):
                raise ValueError("scored Emmaton observation is not exact frozen event-time data")
    np.savez_compressed(args.out/"primary-support.npz",**support)
    result={"schema":1,"plan_sha256":run.sha(args.plan),"matched_signature":run.digest(declaration),
        "primary_manifest_sha256":run.sha(args.primary/"manifest.json"),"primary_receipts":receipts,
        "code_sha256":{str(p):run.sha(p) for p in (Path(__file__),HERE/"run.py",HERE.parent/"salinity_attribution/metrics.py")},
        "source_file_sha256":run.sha(source[0]["FILE"]),"source_dss_read":source_receipt,
        "observation_store_sha256":run.sha(args.frozen/"gauges.sqlite"),"overlap_duplicates_identical":duplicates,
        "full_interval_series":{key:series_stats(value,start,end-1) for key,value in rows.items()},
        "events":events,"support_sha256":run.sha(args.out/"primary-support.npz"),
        "interpretation":"An ingestion/representation diagnostic, not new forecast scores. Frozen scored observations remain unchanged. All nonnegative finite raw values are retained, flags disclosed; these preliminary data are not independently QA/QC approved. Two prescribed hourly identities are descriptive, not a score-selected timing correction. Standard and bottom sensors are not assumed to represent a depth average.",
        "time_convention":"CDEC and DSS labels interpreted as year-round PST, UTC plus8h as declared by existing adapters; no fitted clock shift. Raw date and obsDate are retained in the source cache."}
    run.save(args.out/"primary-results.json",result)
    print(json.dumps({name:{key:row["differences"] for key,row in event["pairs"].items()} for name,event in events.items()},indent=2))


if __name__=="__main__":
    main()
