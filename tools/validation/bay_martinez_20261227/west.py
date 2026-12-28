"""Apply exactly the tide-history diagnostic to all five western gauges."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import numpy as np

import hours
sys.path.insert(0,str(hours.HERE.parent/"bay_port_20261227"))
import align
import match

METHODS = ("promoted","dsm2",*hours.METHODS)
BANDS = {"all":(6,120),"first":(6,24),"middle":(24,48),"late":(48,120)}


def evaluate():
    groups, receipt = match.load()
    sites = {}
    for site in ("MAL","PCT","MRZ","CLL","EMM"):
        obs = {}
        for g in groups.values():
            for row in g[site]:
                t = row["reading"]
                assert obs.setdefault(t,row["observed"])==row["observed"]
        result = dict(available=len(obs), cohorts={})
        allrows = []
        for label,g in groups.items():
            original,aligned,audit = align.pair(g[site])
            kept,skipped = [],[]
            counts = Counter()
            design = []
            for issue in sorted({r["issue"] for r in g[site]}):
                support = [t for t in obs if t<=issue-3600]
                latest = max(support) if support else None
                hist = hours.history(obs,latest,max_gap=6) if latest is not None else None
                rows = [r for r in aligned if r["issue"]==issue]
                if not rows or hist is None:
                    skipped.append(issue)
                    continue
                values,n = hist
                target = np.array([r["reading"] for r in rows])
                est = hours.predict(latest,values,target)
                design.append(dict(issue=issue,cutoff=latest,hours=n,n=len(target)))
                for j,r in enumerate(rows):
                    t = int(target[j])
                    counts[str(t-r["target"])] += 1
                    kept.append(dict(t=t,lead=r["lead"],obs=r["observed"],promoted=r["promoted"],dsm2=r["dsm2"],
                                     **{k:float(pred[j]) for k,pred in est.items()}))
            result["cohorts"][label] = dict(pairs=len(original),sampling=dict(audit),excluded=skipped,
                                             retained=design,offsets=dict(counts),
                                             scores=hours.bands(kept,BANDS,METHODS))
            allrows.extend(kept)
        result["combined"] = hours.bands(allrows,BANDS,METHODS)
        sites[site] = result
    return dict(source=receipt, stations=sites, hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (Path(__file__),Path(hours.__file__),Path(match.__file__),Path(align.__file__),Path(hours.sea.__file__))})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
