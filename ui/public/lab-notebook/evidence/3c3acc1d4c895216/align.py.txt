"""Score both models at a common observation instant without changing measurements."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import math

import match


def pair(rows):
    def key(r):
        return r["issue"], r["published"], r["channel"], r["target"]
    samples = {key(r):r for r in rows}
    assert len(samples)==len(rows)
    audit = Counter()
    before, after = [], []
    for r in rows:
        shift = r["reading"]-r["target"]
        new = dict(r)
        if shift:
            step = 3600 if shift>0 else -3600
            other = samples.get((*key(r)[:3],r["target"]+step))
            if other is None:
                reason = "edge" if r["lead"]+step/3600 not in range(6,120) else "gap"
                audit[reason] += 1
                continue
            assert min(other["target"],r["target"]) < r["reading"] < max(other["target"],r["target"])
            for method in ("promoted","dsm2"):
                new[method] = r[method]+shift/step*(other[method]-r[method])
        audit["interpolated" if shift else "exact"] += 1
        elapsed = (r["reading"]-r["issue"])/3600
        if any(a<=r["lead"]<b and not a<=elapsed<b for a,b in match.SPANS):
            audit["crosses_band"] += 1
        before.append(r)
        after.append(new)
    assert audit["gap"]+audit["edge"]+len(before) == len(rows)
    return before, after, audit


def compare(s,other):
    if not s["n"] or other not in s:
        return None
    return s["promoted"]["rms"]<s[other]["rms"]


def evaluate():
    data,digest = match.load()
    out = dict(source=digest, scripts={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in (Path(__file__),Path(match.__file__))}, cohorts={})
    for cohort, group in data.items():
        rows = {}
        totals = Counter()
        for site, values in group.items():
            a,b,audit = pair(values)
            totals.update(audit)
            rows[site] = dict(full=match.scores(values), original=match.scores(a), aligned=match.scores(b),
                              sampling=dict(audit), bands={"original":match.split(a),"aligned":match.split(b)})
        summary = {}
        for other in ("dsm2","last"):
            eligible = [s for s,r in rows.items() if all(compare(r[k],other) is not None
                                                        for k in ("full","original","aligned"))]
            summary[other] = {"sites":len(eligible), **{
                k:sum(compare(rows[s][k],other) for s in eligible) for k in ("full","original","aligned")}}
            for k in (True,False):
                summary[other]["gain" if k else "loss"] = [
                    s for s in eligible if compare(rows[s]["aligned"],other)==k
                    and compare(rows[s]["original"],other)!=k]
        out["cohorts"][cohort] = dict(sites=rows, sampling=dict(totals), wins=summary)
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
