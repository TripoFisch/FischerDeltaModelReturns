"""Comparison to subsequent gate flow, never used as an observed operation log."""
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict
import numpy as np
import clock_rule as c

D,H=c.D,c.H


def score(a,rule,start,end,issue,receipt):
    hourly=defaultdict(list)
    all_hours,storm=[],[]
    complete=defaultdict(list)
    rolling=defaultdict(list)
    counts=dict(attempts=0,assessed=0,daily=0,classified=0,full_time=0,full_valid=0)
    changes=[]
    for t in range(start,end-8*H+1,H):
        counts["attempts"]+=1
        state=c.estimate(a,t,rule,receipt=receipt)
        if state is None:
            continue
        counts["assessed"]+=1
        target=c.evidence(a,t,rule)
        if target is not None:
            month=datetime.fromtimestamp(t,timezone.utc).month
            row=(state,target)
            hourly[month].append(row)
            all_hours.append(row)
            if t>=issue:
                storm.append(row)
            if state[0]!=state[1]:
                changes.append([t,*state,target])
        if t%D:
            continue
        counts["daily"]+=1
        n=min(14,(end-t)//D)
        counts["full_time"]+=int(n==14)
        truth=[c.day(a,t+i*D,rule) for i in range(n)]
        valid=n==14 and None not in truth
        counts["full_valid"]+=int(valid)
        for k,v in enumerate(truth,1):
            if v is None:
                continue
            rolling[k].append((state,v))
            if valid:
                complete[k].append((state,v))
            counts["classified"]+=1
    def leads(d):
        return {str(i):c.errors(d[i]) for i in range(1,15)}
    return dict(support=counts,all=c.errors(all_hours),storm=c.errors(storm),
                months={str(i):c.errors(v) for i,v in hourly.items()},changes=changes,
                rolling=leads(rolling),complete=leads(complete))


def evaluate():
    meta,a,*_=c.sources()
    begin=1775026800+2*D
    records={k:score(a,meta["rule"],begin,meta["end"],meta["origin"],r)
             for k,r in (("measured",False),("received",True))}
    files=(Path(__file__),Path(c.__file__),Path(c.gates.__file__),c.FILE,c.FILE.with_suffix(".json"))
    return dict(records=records,hashes={p.name:c.sha(p) for p in files})
