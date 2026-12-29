"""Read historical CO-OPS current profiles and seal all forecast minutes."""
from datetime import datetime,timedelta
from urllib.parse import urlencode
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
from download import SCHEDULE,BASE,checked,inspect,get
from observation import stamp,iso
from observed import finite,layers
from spread import project

SHOAL = "SFB1322"
STEP = 6
DAY = 240
F = Path("frozen")


def supplement(stage):
    """Separate exploratory four-bin site never enters the primary result."""
    assert stage in ("history","targets")
    if stage=="targets":
        assert SHOAL in json.loads(Path("predictions.json").read_text())
    first = datetime.fromisoformat(SCHEDULE[SHOAL])
    for week in (range(4) if stage=="history" else range(4,6)):
        b = first+timedelta(weeks=week)
        e = b+timedelta(days=6)
        params = dict(product="currents",station=SHOAL,bin=0,time_zone="gmt",
                      units="metric",begin_date=b.strftime("%Y%m%d"),
                      end_date=e.strftime("%Y%m%d"),format="json",
                      application="FischerDeltaNotebook")
        doc = get(f"{SHOAL}-{week}.json",BASE+"api/prod/datagetter?"+urlencode(params))
        print(week,len(doc.get("data",[])),flush=True)


def metadata(site):
    doc = checked(site+".json")
    status = inspect(site,doc)
    st = doc["stations"][0]
    dep = st["deployments"]
    bins = st["bins"]["bins"]
    assert status=="eligible" or (site==SHOAL and status=="fewer than six bins")
    assert all(b["num"]==i+1 and b["qc_flag"]==1 for i,b in enumerate(bins))
    depths = np.array([b["depth"] for b in bins])
    assert (np.diff(depths)<0).all()
    assert site!=SHOAL or len(bins)==4
    return dict(site=site,location=st["name"],latitude=st.get("lat"),longitude=st.get("lng"),
                first=dep["first_good_data"],last=dep["last_good_data"],
                axis=dep["flood_direction_degrees"],depths=depths.tolist(),
                source=status,start=SCHEDULE[site],issue=iso(stamp(SCHEDULE[site])+28*1440))


def samples(meta,target):
    site = meta["site"]
    start = stamp(meta["start"])+int(target)*28*1440
    end = start+(14 if target else 28)*1440
    bins = len(meta["depths"])
    channel = {}
    for w in (range(4,6) if target else range(4)):
        doc = checked(f"{site}-{w}.json")
        if "data" not in doc:
            continue
        assert doc["metadata"]["id"].upper()==site
        for row in doc["data"]:
            ts = stamp(row["t"])
            assert start<=ts<end
            if not stamp(meta["first"])<=ts<=stamp(meta["last"]):
                meta["outside_target" if target else "outside_history"] = (
                    meta.get("outside_target" if target else "outside_history",0)+1)
                continue
            j = int(row["b"])-1
            assert 0<=j<bins
            values = channel.setdefault(ts,{})
            assert j not in values
            values[j] = (row["s"],row["d"])
    # Preserve the instrument's exact shifted minute. Missing six-minute
    # slots stay NaN and cannot bridge a reversal.
    actual = sorted(channel)
    if not actual:
        return None
    assert actual[0]>=stamp(meta["first"]) and actual[-1]<=stamp(meta["last"])
    grid = [actual[0]]
    for ts in actual[1:]:
        while ts-grid[-1]>7:
            grid.append(grid[-1]+6)
        assert 5<=ts-grid[-1]<=7
        grid.append(ts)
    times = np.r_[np.arange(actual[0]-6,start-1,-6)[::-1],grid,np.arange(actual[-1]+6,end,6)]
    assert np.all(abs(np.diff(times)-STEP)<=1)
    speed = np.full((len(times),bins),np.nan)
    angle = speed.copy()
    for i,ts in enumerate(times):
        for j,(s,d) in channel.get(ts,{}).items():
            if s is None or not str(s).strip() or not 0<=float(s)<=600:
                continue
            if float(s) and (d is None or not str(d).strip() or not 0<=float(d)<=360):
                continue
            speed[i,j] = float(s)/100
            angle[i,j] = (float(d) if float(s) else 0.)-meta["axis"]
    return times,speed,angle,actual[0],actual[-1]


def profile(site,data):
    t,speed,angle,_,_ = data
    v = speed*np.cos(np.radians(angle))
    if site==SHOAL:
        yield "four",layers(v)
        yield "three",np.column_stack([(2*v[:,0]+v[:,1])/3,(v[:,1]+2*v[:,2])/3])
        yield "pair",v[:,1:3].copy()
        return
    for label,offset in [("primary",0),("plus",10),("minus",-10)]:
        yield label,layers((speed*np.cos(np.radians(angle-offset)))[:,:-1])
    if v.shape[1]>=7:
        inside = layers(v[:,1:-2])
        inside[~finite(layers(v[:,:-1]))] = np.nan
        yield "inner",inside


def digest(values):
    return {k:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
            for k,a in sorted(values.items())}


def sealed(site,label,proof):
    with np.load(F/(site+"-"+label+".npz")) as z:
        values = {k:z[k] for k in z.files}
    assert digest(values)==proof[site][label]
    return values


def one(site):
    meta = metadata(site)
    proof = {}
    data = samples(meta,False)
    if data is None:
        meta["status"] = "missing history"
        return meta,proof
    t = data[0]
    start = stamp(meta["start"])
    issue = start+28*1440
    assert t[-1]<issue and t[0]>=start
    meta["fit_profiles"] = {}
    for label,x in profile(site,data):
        valid = finite(x)
        x[~valid] = np.nan
        counts = [int(valid[(t>=start+j*1440)&(t<start+(j+14)*1440)].sum())
                  for j in (0,14)]
        meta["fit_profiles"][label] = counts
        if min(counts)<.8*14*DAY:
            continue
        # Freeze all six possible minute offsets. No future instrument clock
        # or observation is needed to construct or choose a set of predictions.
        values = {}
        for offset in range(6):
            target = issue+offset+np.arange(DAY*14)*6
            audit = []
            fields = project(t,x,target,audit)
            for key,y in fields.items():
                values.setdefault(key,np.full((14*1440,2),np.nan))[offset::6] = y
        assert all(finite(y).all() for y in values.values())
        proof[label] = digest(values)
        dest = F/(site+"-"+label+".npz")
        if dest.exists():
            with np.load(dest) as z:
                assert digest(z)==proof[label]
        else:
            np.savez(dest,**values)
    meta["status"] = "sealed" if proof else "training coverage"
    return meta,proof


def freeze():
    from concurrent.futures import ProcessPoolExecutor
    F.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        pairs = list(pool.map(one,SCHEDULE))
    inventory = [m for m,p in pairs]
    proof = {m["site"]:p for m,p in pairs if p}
    for name,data in [("instrument",inventory),("predictions",proof)]:
        path = Path(name+".json")
        if path.is_file():
            assert json.loads(path.read_text())==data
        else:
            path.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    for m in inventory:
        print(m["site"],m["status"],m["fit_profiles"] if "fit_profiles" in m else "")


if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze()
    else:
        supplement(sys.argv[1])
