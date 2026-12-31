"""Observe three instruments only. Do not read a forecast, benchmark or model archive."""
from datetime import datetime, timezone
import csv
import json
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np

from fdmr_adapters.cdec import MISSING,to_utc
from fdmr_adapters.units import FT,CFS
from get_meter import sha,ROOT


HERE = Path(__file__).resolve().parent
SITES = ("MIR","SUT","RYF")
SENSOR = {1:("FEET",FT),20:("CFS",CFS),21:("FT/SEC",FT)}
PARAM = dict(Stations=",".join(SITES),SensorNums="1,20,21",dur_code="E",Start="2026-09-17",End="2026-10-03")
URL = ROOT+"req/JSONDataServlet?"+urlencode(PARAM)


def utc(date):
    return int(datetime.fromisoformat(date).replace(tzinfo=timezone.utc).timestamp())+28800


def iso(t):
    return datetime.fromtimestamp(int(t),timezone.utc).isoformat()


def acquire(p):
    if not p.exists():
        with urlopen(URL, timeout=55) as stream:
            data = stream.read()
        assert {r["stationId"] for r in json.loads(data)}==set(SITES)
        with p.open("xb") as f:
            f.write(data)
    if (HERE/"summary.json").exists():
        assert sha(p)==json.loads((HERE/"summary.json").read_bytes())["sha256"]


def collect(p,down,meter):
    t = np.arange(utc("2026-09-03")+900,utc("2026-10-17")+1,900)
    assert len(t)==44*96 and np.all(np.diff(t)==900)
    y = {(s,k):np.full(len(t),np.nan) for s in SITES for k in SENSOR}
    outer = HERE.parent/"fork_downstream_20261231"
    earlier = HERE.parent/"sutter_meter_coverage_20261230"
    old = json.loads((outer/"signs.json").read_bytes())["pages"]
    upstream = json.loads((earlier/"paired.json").read_bytes())["pages"]
    # The servlet ends at midnight Pacific daylight time in September.
    # Its returned event stamps use fixed Pacific standard time. Match
    # the physical overlap of actual event pages without shifting data.
    boundary = {utc(date)-3600:date for date in (PARAM['Start'],PARAM['End'])}
    matches = {v:0 for v in boundary.values()}
    def insert(path,names,first,last,external):
        used = set()
        for row in json.loads(path.read_bytes()):
            s,k = row["stationId"],row["SENSOR_NUM"]
            if s not in names:
                continue
            unit,factor = SENSOR[k]
            assert row["units"]==unit and row["date"]==row["obsDate"] and row["durCode"]=="E"
            stamp = to_utc(row["date"])
            if not first<=stamp<=last or not t[0]<=stamp<=t[-1]:
                continue
            i = np.searchsorted(t,stamp)
            assert t[i]==stamp and (s,k,i) not in used
            used.add((s,k,i))
            x = row["value"]
            if x in MISSING or x is None or (row.get("dataFlag") or "").strip():
                continue
            assert np.isfinite(x)
            if external and stamp in boundary:
                if np.isfinite(y[s,k][i]):
                    assert y[s,k][i]==x*factor
                    key = boundary[stamp]
                    matches[key] += 1
            y[s,k][i] = x*factor
    for label,date in (("sep03","2026-09-03"),("oct03","2026-10-03")):
        name = label+".json"
        assert sha(down/name)==old[name]["sha256"]
        assert sha(meter/name)==upstream[name]["sha256"]
        insert(down/name,("MIR","RYF"),utc(date)-3600,utc(date)+14*86400-3600,False)
        insert(meter/name,("SUT",),utc(date)-3600,utc(date)+14*86400-3600,False)
    insert(p,SITES,utc("2026-09-17")-3600,utc("2026-10-03")-3600,True)
    return t,y,matches


def blocks(t,y,offset):
    common = np.isfinite(np.array(list(y.values()))).all(axis=0)
    for i in range(offset,len(t)-99,100):
        ok = common[i:i+100]
        row = dict(offset=offset,from_utc=iso(t[i]-900),to_utc=iso(t[i+99]),n=int(ok.sum()))
        for s in SITES:
            z,q,v = (y[s,k][i:i+100][ok] for k in SENSOR)
            row.update({s+"_"+k:float(x.std()) if ok.sum()>=90 else None
                        for x,k in ((z,"stage"),(q,"flow"),(v,"current"))})
            row[s+"_area"] = float(q.std()/v.std()) if ok.sum()>=90 else None
            row[s+"_wrong"] = int(((q*v<0)&(abs(v)>.05)&(abs(q)>5.)).sum())
        for s in ("MIR","SUT"):
            for k in ("flow","current","stage"):
                row[s+"_ratio_"+k] = row[s+"_"+k]/row["RYF_"+k] if ok.sum()>=90 else None
        yield row


def detect(rows,metric):
    def avg(group,k):
        return float(np.mean([r[k] for r in group]))
    values = []
    for j in range(3,len(rows)-2):
        stamp = rows[j]["from_utc"]
        if not iso(utc(PARAM["Start"]))<=stamp<=iso(utc(PARAM["End"])):
            continue
        prior,next_three = rows[j-3:j],rows[j:j+3]
        if min(r["n"] for r in prior+next_three)<90:
            continue
        series = np.log([r["MIR_ratio_"+metric] for r in prior+next_three])
        values.append((float(series[3:].mean()-series[:3].mean()),j))
    if not values:
        return None
    delta,j = max(values)
    before,after = rows[j-3:j],rows[j:j+3]
    means = {k:[avg(before,k),avg(after,k)] for k in rows[0] if "ratio" in k or k.endswith("_area")}
    return dict(transition_utc=rows[j]["from_utc"],log_jump=delta,means=means)


def run(p,down,meter,out):
    acquire(p)
    t,y,matches = collect(p,down,meter)
    rows = []
    summary = dict(seen_stations=SITES,seen_start=PARAM["Start"],seen_end=PARAM["End"],
                   url=URL,sha256=sha(p),boundary_matches=matches,steps={})
    for offset in (0,50):
        current = list(blocks(t,y,offset))
        rows.extend(current)
        summary["steps"][offset] = {k:detect(current,k) for k in ("flow","current")}
    out.mkdir(mode=0o700)
    with (out/"blocks.csv").open("x",newline="") as f:
        writer = csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
