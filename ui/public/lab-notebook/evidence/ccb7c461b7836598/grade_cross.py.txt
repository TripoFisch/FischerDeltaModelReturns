"""Separate paper operations, hydraulic input, gate-head passage and downstream measurement."""
from datetime import datetime,timedelta,timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import sys

import numpy as np

from audit_river import PATHS,STATIONS_USED,LOCATIONS
from common_grade import obs
from cross_flow import CASES,DAYS,HERE,NAMES,read,digest
from gate_check import states,write,CALENDAR
from grade_sections import rows

PACIFIC = ZoneInfo("America/Los_Angeles")
BUDGET = HERE.parent/"fork_balance_20261231"
DATES = ("operations","announcements")
HASH = ("a35596db4d1652b2c7fb2550a71342bbad4e5dc438110aae5e1264903842b27e",
        "791f3e14dc71f9146dcc1b3882af907d6adae2bc9f69fe69ee0b19af2e95920d")
SHIFTS = (-1,0,1)
WEEKS = ("both","week1","week2")
SETTINGS = ("closed","open","transition")
METERS = ("FPT","SUT","SSS","SDC","DLC")
IX = [STATIONS_USED.index(s) for s in METERS]


def local(text):
    return datetime.fromisoformat(text).replace(tzinfo=PACIFIC)


def utc(when):
    return datetime.fromtimestamp(when,timezone.utc).isoformat(timespec="minutes")


def announcements():
    files = [HERE/(k+".csv") for k in DATES]
    assert tuple(digest(f) for f in files)==HASH
    events = rows(files[0])
    calendar = tuple((r["action_local"][5:].replace("T"," "),r["setting"]) for r in events)
    assert calendar==CALENDAR
    result = []
    for notice in rows(files[1]):
        planned = int(local(notice["planned_local"]).timestamp())
        # Date-only notice is a sensitivity bound, never proof of an archived vintage.
        latest = int((local(notice["published_date"])+timedelta(days=1)).timestamp())
        for d in DAYS:
            issue,stop = (CASES[d][k] for k in ("issue","last"))
            result.append(dict(day=d,issued=utc(issue),ends=utc(stop),planned=utc(planned),
                               state=notice["setting"],record=notice["record_kind"],
                               bound=utc(latest),earlier=latest<=issue,verified_receipt=False,
                               in_scope=issue<planned<=stop,day_only_order=latest<=issue<planned<=stop))
    return result


def seal(raw,work,out):
    links = read(BUDGET/"receipt.json")["records"]
    fixed = None
    cards = {}
    for d in DAYS:
        cards[d] = {}
        for m in NAMES:
            file = raw/(d+"-"+m+".npz")
            note = read(file.with_suffix(".json"))
            assert note["digest"]==digest(file)
            assert note["day"]==d and note["method"]==m
            assert note["water"]==CASES[d]["water_sha256"]
            assert note["archive"]==digest(work/file.name)==links[d][m]["digest"]
            if fixed is None:
                fixed = note["rule"]
            assert note["rule"]==fixed
            cards[d][m] = note
    out.mkdir(mode=0o700)
    receipt = dict(records=cards,source=HASH,link=digest(BUDGET/"receipt.json"))
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    return links,cards


def sequences(mask,minimum):
    mask = np.asarray(mask,bool)
    edge = np.diff(np.r_[0,mask.astype(int),0])
    first,last = np.flatnonzero(edge==1),np.flatnonzero(edge==-1)
    answer = np.zeros_like(mask)
    events,maxsteps = 0,0
    for a,b in zip(first,last,strict=True):
        if b-a>=minimum:
            answer[a:b] = True
            events += 1
            maxsteps = max(maxsteps,b-a)
    return answer,events,maxsteps


def gate(when,head):
    # At the quarter-hour keep only sustained contradictions of the stable log.
    passage,closed_count,closed_long = sequences((when=="closed") & (abs(head)>5.),4)
    quiet,quiet_count,quiet_long = sequences((when=="open") & (head==0.),24)
    return passage|quiet,dict(passages=closed_count,longest_passage=closed_long,
                              quiet=quiet_count,longest_quiet=quiet_long)


def mean(x):
    return float(x.mean()) if len(x) else None


def rms(x):
    return float(np.mean(x**2)**.5) if len(x) else None


def where(t,week):
    take = np.ones(len(t),bool)
    if week=="week1":
        take[2016:] = False
    elif week=="week2":
        take[:2016] = False
    return take


def head_report(when,data,week,detail):
    t = data["t"]
    flow,request = data["flow"],data["request"]
    assert np.all(np.diff(t)==300) and np.isfinite(flow).all()
    for state in SETTINGS:
        mask = where(t,week) & (when==state)
        head,tail = flow[mask].T
        midpoint = .5*(head+tail)
        request_here = request[mask]
        contradiction = (request_here>0.) if state=="closed" else request_here==0.
        if state=="transition":
            contradiction = np.zeros_like(request_here,dtype=bool)
        attrib = data.get("gate")
        yield dict(week=week,state=state,n=len(head),mismatch=int(contradiction.sum()),
                   request_mean=mean(request_here),input_zero=int((request_here==0.).sum()),
                   solver_input_difference=int(np.sum(attrib[mask]!=request_here)) if attrib is not None else None,
                   mean=mean(head),absolute=mean(abs(head)),rms=rms(head),through=int((abs(head)>5.).sum()),
                   small=int(((abs(head)<=5.) & (head!=0.)).sum()),head_zero=int((head==0.).sum()),
                   moving_inside=int(((head==0.) & (midpoint!=0.)).sum()),meter_rms=rms(midpoint),**detail)


def scores(x,y):
    assert np.isfinite(x+y).all()
    strong = (abs(x)>5.) & (abs(y)>5.)
    return dict(n=len(x),model=mean(x),measured=mean(y),bias=mean(x-y),rmse=rms(x-y),
                strong=int(strong.sum()),opposed=int((strong & (x*y<0.)).sum()))

def reporting(day,method,meter,rows,t,source,axis,observed,truth,links,proof):
    record = dict(day=day,method=method,shift=axis)
    five = states(source["t"],axis)
    quarter = states(t,axis)
    assert np.array_equal(five[2::3],quarter)
    through = source["flow"][2::3,0]
    mismatch,_ = gate(quarter,through)
    sections = list(PATHS["upper"][1])
    accounted = np.column_stack([truth[s][:,0] for s in sections])
    sufficient = np.isfinite(accounted).all(axis=1)
    adequate = bool(sufficient.sum()>=1008 and sufficient[:672].any() and sufficient[672:].any())
    assert adequate==proof
    signed = all(links[day][method]["passes"].values())
    stable = quarter!="transition"
    for week in WEEKS:
        include = where(source["t"],week)
        weekq = include[2::3]
        _,duration = gate(quarter[weekq],through[weekq])
        for effect in head_report(five,source,week,duration):
            meter.append(dict(**record,**effect))
        for loc in LOCATIONS:
            block = observed[loc][:,IX]
            measured = np.column_stack([truth[s][:,0] for s in METERS])
            common = np.isfinite(measured).all(axis=1)
            control = dict(**record,week=week,location=loc,support=adequate,closed=signed)
            arm = block[:,1:3].sum(axis=1)
            target = measured[:,1:3].sum(axis=1)
            values = {"pair":(arm,target)}
            for j,name in enumerate(METERS):
                if name in ("SUT","SSS") or loc=="USBR":
                    values[name] = block[:,j],measured[:,j]
            for state in SETTINGS:
                include_state = weekq & (quarter==state)
                for s,(x,y) in values.items():
                    active = include_state & np.isfinite(y)
                    if active.any():
                        rows.append(dict(**control,condition=state,site=s,**scores(x[active],y[active])))
            for state,select in (("passage",mismatch & (quarter=="closed")),
                                 ("quiet",mismatch & (quarter=="open")),
                                 ("other",stable & ~mismatch),("stable",stable)):
                valid = select & weekq & common
                if state=="stable" or week=="both" or valid.any():
                    for site,(x,y) in (("pair",values["pair"]),("DLC",(block[:,4],measured[:,4]))):
                        rows.append(dict(**control,condition=state,site=site,**scores(x[valid],y[valid])))


def criterion(rows):
    index = {(r["day"],r["method"],r["shift"],r["location"],r["condition"],r["site"]):r
             for r in rows if r["week"]=="both" and r["condition"] in ("passage","quiet","other")}
    grouped = {}
    for method in NAMES:
        decision = {}
        for flag in ("passage","quiet"):
            result = {}
            for d in DAYS:
                reason = set()
                for shift in SHIFTS:
                    for loc in LOCATIONS:
                        for s in ("DLC","pair"):
                            key = d,method,shift,loc
                            adverse = index[*key,flag,s]
                            regular = index[*key,"other",s]
                            if not adverse["closed"]:
                                reason.add("numerical")
                            if not adverse["support"]:
                                reason.add("budget")
                            if min(adverse["n"],regular["n"])<96:
                                reason.add("sparse")
                            elif adverse["rmse"]<=regular["rmse"]:
                                reason.add(s+"_error")
                result[d] = sorted(reason)
            passed = [d for d in DAYS[2:] if not result[d]]
            decision[flag] = dict(gates=result,later=passed,qualifies=len(passed)>=2)
        grouped[method] = decision
    return grouped


def control_intervals(day,method,source):
    t = source["t"]
    for name in ("request","gate"):
        if name not in source:
            continue
        y = source[name]
        change = np.flatnonzero(np.diff(y)!=0.)+1
        for i in (0,*change.tolist()):
            yield dict(day=day,method=method,field=name,utc=utc(int(t[i])),initial=i==0,value=float(y[i]))


def main(private,lab,raw,work,out):
    notices = announcements()
    links,receipts = seal(raw,work,out)
    supported = {r["day"]:r["eligible"]=="True" for r in rows(BUDGET/"coverage.csv")
                 if r["path"]=="upper" and r["coverage"]=="flow"}
    scores_by_arm,head,inputs = [],[],[]
    for day in DAYS:
        reference = None
        for m in NAMES:
            file = day+"-"+m+".npz"
            with np.load(raw/file,allow_pickle=False) as f:
                source = {k:f[k] for k in f.files}
            if m!="dsm":
                diff = int((source["gate"]!=source["request"]).sum())
                assert diff==receipts[day][m]["different"]
            inputs.extend(control_intervals(day,m,source))
            with np.load(work/file,allow_pickle=False) as f:
                t = f["t"]
                np.testing.assert_array_equal(t,source["t"][2::3])
                station = {k:f[k] for k in LOCATIONS}
            if reference is None:
                reference = source
                truth,_ = obs(day,t,private,lab)
            np.testing.assert_array_equal(source["t"],reference["t"])
            np.testing.assert_array_equal(source["request"],reference["request"])
            for shift in SHIFTS:
                reporting(day,m,head,scores_by_arm,t,source,shift,station,truth,links,supported[day])
    result = criterion(scores_by_arm)
    for name,items in (("head",head),("stations",scores_by_arm),("notices",notices),("modeled",inputs)):
        write(out/(name+".csv"),items)
    (out/"decision.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print({m:[v["later"] for v in x.values()] for m,x in result.items()})


if __name__=="__main__":
    main(*(Path(x) for x in sys.argv[1:]))
