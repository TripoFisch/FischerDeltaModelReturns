"""Request independent views of the two constriction flags and a missing transect."""
from western_tiles import capture
from marsh import HERE,MC
import json

if __name__=="__main__":
    observed=json.loads((HERE/"western-limits.json").read_bytes())
    points=[]
    for k in observed[:2]:
        points.append([round(.5*(a+b)) for a,b in zip(k["from_start"]["xy_ft"],k["from_end"]["xy_ft"])])
    width=json.loads((HERE/"western-links.json").read_bytes())["results"]["479"]
    q=[r for r in width["transects"]["25"]["sections"] if not r["levels"]["1.5"]]
    points.append(list(map(round,q[0]["projected_ft"])))
    report={}
    for i,(x,y) in enumerate(points):
        key="slough-check-"+str(i)
        report[key]=capture(key,[x-1000,y-1000,x+1000,y+1000],800,800,True)
    (MC/"registration/west-landmarks.json").write_text(json.dumps(report,indent=1))
