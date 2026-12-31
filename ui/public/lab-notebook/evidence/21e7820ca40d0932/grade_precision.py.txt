"""Grade only complete balanced reruns, retaining failures before any station comparison."""
from pathlib import Path
import json
import sys
from unittest.mock import patch

import numpy as np

from common_grade import assess, obs
from common_water import STATIONS,ATTRIBUTION
from gate_check import write
from control import DAYS,digest,opened
import grade_spur
from precision import NULL,TOLERANCE,TESTS,CREST


def read(path):
    return json.loads(path.read_bytes())


def candidates(raw):
    book = {d:{m:read(raw/(d+"-"+m+".json")) for m in TOLERANCE} for d in DAYS}
    rejection = {}
    allowed = []
    for m in TESTS:
        rejected = []
        for d in DAYS:
            for name in (m,NULL[m]):
                q = book[d][name]
                if not q["solver"] or not q["balances"]:
                    rejected.append(d+" "+name)
        if rejected:
            rejection[m] = rejected
        else:
            allowed.append(m)
    return book,allowed,rejection


def prepare(raw,spur,out):
    book,allowed,rejection = candidates(raw)
    source = read(spur/"receipt.json")
    receipt = {}
    active = sorted(set(allowed)|{NULL[m] for m in allowed})
    for d in DAYS:
        record = book[d]
        baseline = source[d]
        assert record["matched"]["reproduced"]==baseline["details"]["mapped"]["projection"]
        assert record["crest"]["reproduced"]==read(raw.parent/"overflow"/(d+"-crest.json"))["projection"]
        for m,case in record.items():
            if case["solver"]:
                assert digest(raw/(d+"-"+m+".npz"))==case["projection"]
        item = dict(details=record)
        if active:
            assert baseline["details"]["mapped"]["balances"] and baseline["details"]["plain"]["solver"]
            prior = spur/(d+".npz")
            assert digest(prior)==baseline["predictions"]
            with np.load(prior,allow_pickle=False) as z:
                output = {k:z[k] for k in ("t",*ATTRIBUTION,"plain","mapped")}
            for m in active:
                with np.load(raw/(d+"-"+m+".npz"),allow_pickle=False) as z:
                    np.testing.assert_array_equal(z["t"],output["t"])
                    output[m] = z["values"]
            target = out/(d+".npz")
            with target.open("xb") as file:
                np.savez(file,**output)
            item["predictions"] = digest(target)
        receipt[d] = item
    (out/"receipt.json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")
    return book,active,allowed,rejection


def high_subset(private,lab,out,active):
    scores = []
    checks = read(out/"receipt.json")
    for d in DAYS:
        file = out/(d+".npz")
        assert digest(file)==checks[d]["predictions"]
        ticks,grid,_,levels = opened(d)
        j = grid.channel_ids.index(389)
        assert grid.node_ids[grid.net.up[j]]==307
        with np.load(file,allow_pickle=False) as z:
            t = z["t"]
            idx = np.searchsorted(ticks,t)
            np.testing.assert_array_equal(ticks[idx],t)
            high = levels[j][idx,0]>CREST
            truth,_ = obs(d,t,private,lab)
            for site in ("MIR","SUT"):
                target = truth[site][:,0]
                sample = high&np.isfinite(target)
                for m in ["base","dsm","plain","mapped",*active]:
                    flux = z[m][:,list(STATIONS).index(site),0]
                    delta = flux[sample]-target[sample]
                    scores.append(dict(day=d,method=m,site=site,n=int(sample.sum()),sse=float(delta@delta)))
    return scores


def qualify(book,active,allowed,private,lab,out):
    rows,groups,pooled = assess(private,lab,out,methods=(*ATTRIBUTION,"plain","mapped",*active))
    indexed = {(d,k):row for d,x in book.items() for k,row in x.items()}
    with patch.object(grade_spur,"OPTIONS",allowed),patch.object(grade_spur,"NULL",{}):
        verdict = grade_spur.review(["plain",*allowed],indexed,groups,pooled)
    summary = {(r["station"],r["field"],r["method"]):r for r in pooled if r["period"]=="all_later"}
    unusual = high_subset(private,lab,out,active)
    for method,selection in verdict.items():
        checks = selection["checks"]
        comparison = NULL[method]
        for s in ("MIR","SUT"):
            a,b = [summary[s,"discharge",m] for m in (method,comparison)]
            checks[s+"_pooled"] = a["rmse"]<b["rmse"]
            def high(m):
                cases = [r for r in unusual if r["day"] in grade_spur.LATER and r["site"]==s and r["method"]==m]
                return sum(r["n"] for r in cases),sum(r["sse"] for r in cases)
            n,trial = high(method)
            reference_n,reference = high(comparison)
            assert reference_n==n
            checks[s+"_high"] = bool(n and trial<reference)
        for s in ("SSS","RYF","SGG","GES"):
            for field in ("stage","discharge"):
                candidate,control = [summary[s,field,m] for m in (method,comparison)]
                checks[s+"_"+field+"_control"] = candidate["rmse"]<=control["rmse"]
        selection["passed"] = all(checks.values())
    write(out/"high.csv",unusual)
    write(out/"native.csv",[r for r in rows if r["method"] in active])
    write(out/"pooled.csv",pooled)
    return verdict


def main(private,lab,spur,raw,out):
    out.mkdir(mode=0o700)
    book,active,eligible,rejected = prepare(raw,spur,out)
    verdict = qualify(book,active,eligible,private,lab,out) if eligible else {}
    result = dict(scored=verdict,withheld=rejected)
    (out/"decision.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("Scoreable",eligible,"Withheld",list(rejected))


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
