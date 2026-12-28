"""Independent projection of the mapped gauges on directed archived channels."""
from pathlib import Path
import hashlib
import json
import sys
import tomllib
import zipfile
import math

import numpy as np

import transect_scores as scores
HERE=scores.HERE
sys.path.insert(0,str(HERE.parent/"bay_port_20261227"))
import position

OVERLAYS=position.REG/"overlays.toml"


def locations():
    current=tomllib.loads(OVERLAYS.read_text("utf8"))
    possible=set(scores.SITES)|{"SJJ"}
    return {s["site"]:[s["lon"],s["lat"]] for s in current["stations"] if s["site"] in possible}


def extract(path):
    with path.open("rb") as f:
        sha=hashlib.file_digest(f,"sha256").hexdigest()
    assert sha==json.loads(position.ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    with zipfile.ZipFile(path) as z:
        geo=json.loads(z.read("geometry.json"))
    nodes={r["id"]:[r["lon"],r["lat"]] for r in geo["nodes"]}
    channels={}
    for r,line in zip(geo["elements"],geo["lines"],strict=True):
        if len(line)<2:
            continue
        channels[r["id"]]=dict(line=line,up=r["up"],down=r["down"],up_xy=nodes[r["up"]],
                              down_xy=nodes[r["down"]],width=r.get("width_m"),length=r["end_m"])
    rank={site:sorted(channels,key=lambda k:position.project(channels[k]["line"],*xy)["cross_m"])[:3]
          for site,xy in locations().items()}
    named=set()
    for key in scores.CASES:
        receipt=json.loads((HERE/("transect-"+key+".json")).read_bytes())
        named.update(s["channel"] for s in receipt["stations"].values())
    keep=named.union(*rank.values())
    payload=dict(archive=sha,rank=rank,available=len(channels),
                 channels={j:channels[j] for j in sorted(keep) if j in channels})
    (HERE/"map.json").write_bytes((json.dumps(payload,indent=2,allow_nan=False)+"\n").encode())


def describe(ch,xy):
    line=ch["line"]
    fwd=math.dist(line[0],ch["up_xy"])+math.dist(line[-1],ch["down_xy"])
    rev=math.dist(line[-1],ch["up_xy"])+math.dist(line[0],ch["down_xy"])
    out=dict(up=ch["up"],down=ch["down"],from_xy=ch["up_xy"],to_xy=ch["down_xy"],
             directed=fwd<rev and fwd<.002,length=ch["length"],width=ch["width"])
    if xy:
        d=position.project(line,*xy)
        out.update(d,station_m=d["fraction"]*ch["length"])
    return out


def interpolate(fraction,profile):
    x=np.clip(4.*fraction,0.,4.)
    k=min(int(x),3)
    return profile[:,k]+(x-k)*(profile[:,k+1]-profile[:,k])


def evaluate():
    src=HERE/"map.json"
    geometry=json.loads(src.read_bytes())
    assert geometry["archive"]==json.loads(position.ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    xy=locations()
    by=geometry["channels"]
    nearest={}
    for site,ranking in geometry["rank"].items():
        nearest[site]=[dict(channel=k,**describe(by[str(k)],xy[site])) for k in ranking]
        offsets=[c["cross_m"] for c in nearest[site]]
        assert offsets==sorted(offsets)
    events={}
    for key in scores.CASES:
        info,data,rows,sha=scores.load(key)
        trials={}
        for site in scores.SITES:
            cfg=info["stations"][site]
            ch=by.get(str(cfg["channel"]))
            trial=trials[site]=dict(config=cfg,record=sha)
            if not ch:
                trial["reason"]="channel absent"
                continue
            d=describe(ch,xy.get(site))
            trial["line"]=d
            same=all(d[k]==cfg[k] for k in ("up","down")) and d["directed"]
            trial["matches_direction"]=same
            if site not in xy or not same or abs(d["length"]/cfg["length"]-1)>.02:
                trial["reason"]="no identical station and directed reach"
                continue
            trial["offset_m"]=float(d["fraction"]*cfg["length"]-cfg["x"])
            if not d["width"] or d["cross_m"]>d["width"]/2:
                trial["reason"]="outside nominal width"
                continue
            days,ok,held=scores.supported(info,data,rows,site)
            if not ok.any():
                trial["reason"]="no qualifying days"
                continue
            a=data[site][ok]
            z=days[ok]
            test=interpolate(d["fraction"],a[:,3:])
            trial.update(n=len(z),original=scores.components(z,a[:,2]-a[:,0]),
                         projected=scores.components(z,test-a[:,0]))
        events[key]=trials
    files=[src,OVERLAYS,Path(__file__),Path(position.__file__),Path(scores.__file__)]
    return dict(events=events,nearest=nearest,sha256={f.name:scores.digest(f) for f in files})


if __name__=="__main__":
    if len(sys.argv)==2:
        extract(Path(sys.argv[1]))
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
