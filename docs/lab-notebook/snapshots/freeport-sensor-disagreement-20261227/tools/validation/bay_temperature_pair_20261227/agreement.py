"""Paired Freeport thermometers. All flags are counterfactual and never alter observations."""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import numpy as np

from paired import check, LIMIT_C
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bay_freeport_heat_20261227"))
import crosscheck as c
from thermometers import D, H


def context(a, t):
    # Include a day of later observations to exercise issue-time filtering.
    i, j = np.searchsorted(a[:, 0], [t - 7 * D, t + D], side="right")
    return a[i:j]


def analyze(a, b, t, perturb=False):
    x, y = context(a, t), context(b, t)
    z = check(x, y, t, receipt=False)
    reverse = check(y, x, t, receipt=False)
    assert z.status == reverse.status
    if z.constant is not None:
        assert z.constant == reverse.constant[::-1]
    if z.difference is not None:
        assert z.difference == -reverse.difference
    if perturb:
        xx, yy = x.copy(), y.copy()
        xx[xx[:, 0] > t, 1] = -999
        yy[yy[:, 0] > t, 1] = 999
        assert check(xx, yy, t, receipt=False) == z
    return z


def timeline(a, b, times, i, j):
    counts = Counter()
    flags = []
    missed = []
    recovery = []
    episode = False
    for t, k, l in zip(times, i, j, strict=True):
        z = analyze(a, b, t)
        counts[z.status] += 1
        different = abs(a[k, 1] - b[l, 1]) > LIMIT_C
        assert z.status in ("unassessed", "sustained", "disagree") if different else z.status in ("agree", "unassessed")
        if z.status == "sustained":
            flags.append([c.iso(t), *z.constant])
        elif different:
            missed.append([c.iso(t), z.status])
        if episode and not different:
            recovery.append([c.iso(t), z.status])
        episode = different
    return dict(n=len(times), counts=dict(counts), missed=missed, sustained=flags, recovery=recovery)


def compare(t, end, a, b, joint, z):
    rows = []
    for name, primary, other, flat in (
        ("cdec", a, b, (True, False)), ("usgs", b, a, (False, True))
    ):
        past = c.window(primary, t)
        if past is None:
            continue
        value = float(past[-1,1])
        use = z.status == "sustained" and z.constant == flat
        changed = float(other[np.searchsorted(other[:, 0], t, side="right") - 1, 1]) if use else value
        lo, hi = np.searchsorted(joint[:,0], [t, end], side="right")
        data = joint[lo:hi]
        for day in range(1, 15):
            start = t + (day-1)*D
            if start >= end:
                break
            subset = data[(data[:,0] > start) & (data[:,0] <= start+D)]
            agree = subset[abs(subset[:,1] - subset[:,2]) <= LIMIT_C]
            for target, clock, temp in [("cdec",subset,subset[:,1]),("usgs",subset,subset[:,2]),
                                        ("agreement",agree,agree[:,1:].mean(axis=1))]:
                if len(np.unique(np.ceil((clock[:,0] - start)/H))) < 18:
                    continue
                errors = c.errors(dict(last=value, alternative=changed), temp)
                rows.append(dict(day=day, source=name, target=target, n=len(temp), issue=c.iso(t),
                                 used=use, last=value, alternative=changed, errors=errors,
                                 harm=errors["last"]["mae"] < errors["alternative"]["mae"]))
    return rows


def table(rows):
    out = {}
    for source in ("cdec", "usgs"):
        for target in ("cdec", "usgs", "agreement"):
            subset = [x for x in rows if x["source"] == source and x["target"] == target]
            groups = {"all": subset, "changed": [x for x in subset if x["used"]],
                      "unaltered": [x for x in subset if not x["used"]]}
            for k, lo, hi in (("day1",1,1), ("week1",1,7), ("week2",8,14), ("day14",14,14)):
                groups[k] = [x for x in subset if lo <= x["day"] <= hi]
            out[source+"-"+target] = {k:dict(harms=sum(bool(r["harm"]) for r in v),
                **c.summarize(v, ("last", "alternative"))) for k,v in groups.items()}
    return out


def evaluate():
    data, b = c.load()
    raw = data["FPT"]
    a = raw[(raw[:,0]>=c.LO)&(raw[:,0]<=c.HI)]
    times, i, j = np.intersect1d(a[:,0], b[:,0], return_indices=True)
    joint = np.column_stack([times, a[i,1], b[j,1]])
    assert len(times) == 20539
    days = {t:end for t,end in c.cases().values()}
    start = int(datetime(2026,5,15,tzinfo=timezone.utc).timestamp())
    issues = sorted(set(range(start,c.HI-D+1,6*H)) | set(days))
    states = Counter()
    receipts = Counter()
    daily, fixed, events = [], [], []
    for t in issues:
        z = analyze(a,b,t,True)
        states[z.status] += 1
        receipts[check(context(a,t), context(b,t), t, receipt=True).status] += 1
        daily.extend(compare(t,t+D,a,b,joint,z))
        if t in days:
            fixed.extend(compare(t,days[t],a,b,joint,z))
        if z.status in ("disagree","sustained"):
            events.append([c.iso(t), z.status, z.constant, z.difference])
    return dict(hashes={p.name:c.sha(p) for p in (Path(__file__),HERE/"paired.py",HERE/"test_paired.py",
                Path(c.__file__),c.FILE,c.c.DATA,c.c.REPORT,c.FILE.with_suffix(".json"))},
                common=timeline(a,b,times,i,j), issues=len(issues), states=dict(states), receipts=dict(receipts),
                events=events, daily=table(daily), fixed=table(fixed), fixed_scores=fixed,
                altered=[x for x in daily if x["used"]])
