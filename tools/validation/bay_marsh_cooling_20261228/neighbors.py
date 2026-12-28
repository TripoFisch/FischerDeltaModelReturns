"""Check transfer one station at a time, leaving that thermometer out."""
from cooling import leads,analyze,summarize,prepare,sha,Path


def evaluate():
    groups,starts,data,pool,received,files=prepare()
    results={}
    for tag in ("interior","rivers"):
        sites={}
        combined=[]
        for s in groups[tag]:
            flags,rows=leads(data[s],s,starts,pool,received)
            assert all(s not in v["measurement"] for v in flags["donors"].values())
            sites[s]=analyze(rows,flags,False)
            combined.extend(rows)
        results[tag]=dict(sites=sites,pooled=summarize(combined,False))
    files["neighbors.py"]=sha(Path(__file__))
    return dict(scores=results,starts=starts,source=files)
