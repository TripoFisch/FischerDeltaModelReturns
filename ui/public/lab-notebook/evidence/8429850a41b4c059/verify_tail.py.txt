"""Validate segment coverage, repeated time controls and lower bounds."""
from collections import defaultdict

import numpy as np

from free_tail import HERE,DAYS,rows,read,cuts,digest,separate


def main():
    report = read(HERE/"receipt.json")
    for key,h in report["sources"].items():
        assert digest(HERE.parent/key)==h
    assert report["cut"]=={k:list(v) for k,v in cuts().items()}
    count = 0
    indexed = defaultdict(dict)
    for item in rows(HERE/"segments.csv"):
        idx = tuple(item[k] for k in ("day","site","method","screen"))
        assert item["period"] not in indexed[idx]
        indexed[idx][item["period"]] = item
        count += 1
    assert count==report["rows"]==len(DAYS)*5*len(report["models"])*len(cuts())*4
    for k,group in indexed.items():
        day,site,model,screen = k
        x,y,z = (group[s] for s in ("before","after","week2"))
        assert int(x["n"])+int(y["n"])==int(z["n"])
        assert abs(float(x["sse"])+float(y["sse"])-float(z["sse"]))<1.e-5
        if int(z["n"]):
            assert abs(float(z["perfect_tail_floor"])**2*int(z["n"])-float(x["sse"]))<1.e-5
            if float(z["sse"]):
                assert abs(float(z["sse_before_share"])-float(x["sse"])/float(z["sse"]))<1.e-9
        if screen!="trim":
            old = indexed[day,site,model,"nominal"]["week2"]
            assert z["n"]==old["n"] and z["sse"]==old["sse"]
    t = np.arange(900,332*3600+1,900)
    first,a,b = separate(t,0,*cuts()["nominal"])
    assert first.sum()==672 and np.all((first|a|b)) and not np.any(a & b)
    assert t[b][0]==cuts()["nominal"][0]*3600
    print("All scores and hypothetical perfect-tail bounds close.")


if __name__=="__main__":
    main()
