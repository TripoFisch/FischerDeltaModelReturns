"""Use earlier prelaunch surveys and distances, without conductivity scores."""
from pathlib import Path
import csv

LOCS=("surface","scale","volume","lagoon","link")
ARMS=["control"]+[k+"_"+s for k in LOCS for s in "123"]
FRONT=(.3022,.3722,.6306)


def inventory(c,val):
    root=Path(val)/"bay_reaches_20261229"
    with (root/"analogue-shape.csv").open() as handle:
        fields=("length","width","depth","variation","nsec","covered","positive","negative")
        allrows={int(r["channel"]):{k:float(r[k]) for k in fields}
                 for r in csv.DictReader(handle) if r["case"]==c}
    donors={k:allrows[k] for k in (205,206,213,297)}
    rows={}
    with (root/(c+"-replacement.csv")).open() as handle:
        for r in csv.DictReader(handle):
            if r["supported"]!="True" or float(r["median"])<=0:
                continue
            uid=int(r["channel"])
            if uid in donors:
                continue
            a=allrows[uid]
            d=min(a["negative"],a["positive"])
            spacing=a["length"]/(a["nsec"]-1)
            rows[uid]=dict(low=float(r["low"]),distance=d,width=a["width"],spacing=spacing)
    return rows,donors


def select(rows,catalogue,name):
    group,k=name.split("_")
    def short(item):
        if group=="scale":
            cutoff={"1":item["spacing"]/2,"2":item["spacing"]*2,"3":item["width"]}[k]
        else:
            cutoff=item["spacing"]
        return item["distance"]<cutoff
    picked=sorted(uid for uid,r in rows.items() if short(r))
    if group=="volume":
        order=sorted(picked,key=lambda uid:(-catalogue[str(uid)]["median"],uid))
        total=sum(catalogue[str(uid)]["median"] for uid in order)
        if k=="1":
            return order[:1]
        if k=="2":
            return sorted(order[1:])
        mass=0.
        first=[]
        for uid in order:
            mass+=catalogue[str(uid)]["median"]
            first.append(uid)
            if mass>=.5*total:
                break
        return sorted(first)
    return picked
