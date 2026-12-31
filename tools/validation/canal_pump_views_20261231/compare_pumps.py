"""Compare exact pre-issue pump measurements against three fixed, untuned reconstructions."""
import argparse
from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import sys
import tempfile

import numpy as np

from fdmr_adapters import cdec
from fdmr_plugins import canal
from fdmr_runner import canals, version_canals
from fdmr_runner.native import Cycle
from fdmr_runner.native.reach import Reach

import measurements as obs

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"watershed_support_20261231"))
from canal_replay import archive
from support import decode

TIMES = np.arange(obs.FIRST, obs.LAST+1, 3600)
EXPORT = {"HRO":"swp", "TRP":"cvp"}
UNITS = {"ec":"uS/cm","temperature":"DEG C"}
LIMITS = {"ec":(1.,60_000.,500.),"temperature":(.5,35.,3.)}


def read(p):
    return json.loads(p.read_bytes())


def measured(folder, site, info):
    doc = info["sources"][site]
    file = folder/(site+".json")
    obs.check(obs.digest(file.read_bytes())==doc["saved"],"changed measurements")
    meta = gzip.decompress((folder/(site+".html.gz")).read_bytes())
    obs.check(obs.digest(meta)==doc["header"]["sha256"],"changed metadata")
    values = {key:np.full(len(TIMES), np.nan) for key in UNITS}
    seen = {key:set() for key in UNITS}
    for row in read(file):
        t = cdec.to_utc(row["date"])
        k = obs.SENSORS[row["SENSOR_NUM"]]
        obs.check(t in TIMES and row["stationId"]==site and row["durCode"]=="H" and
                  row["units"]==UNITS[k] and t not in seen[k], "ambiguous input")
        seen[k].add(t)
        if row.get("dataFlag","").strip() or cdec.to_utc(row["obsDate"])!=t:
            continue
        v = row["value"]
        if v is not None and np.isfinite(v) and LIMITS[k][0]<=v<=LIMITS[k][1]:
            values[k][(t-obs.FIRST)//3600] = v
    return values


def spike_flags(x,threshold):
    """Report sensitivity without altering the primary common sample."""
    high = np.zeros(len(x),bool)
    a,b = x[1:-1]-x[:-2],x[1:-1]-x[2:]
    high[1:-1] = (a*b>0.)&(np.minimum(abs(a),abs(b))>threshold)
    return high


def distance(xy, station):
    lon,lat = station
    z = 6371000.*np.radians(np.array(xy)-(lon,lat))*(np.cos(np.radians(lat)),1.)
    a,b = z[:-1],np.diff(z,axis=0)
    norm2 = (b*b).sum(axis=1)
    fraction = np.divide(-(a*b).sum(axis=1),norm2,out=np.zeros_like(norm2),where=norm2>0)
    return float(np.linalg.norm(a+b*fraction.clip(0,1)[:,None],axis=1).min())


def locations(geom, slots, site):
    distances = sorted((distance(geom["lines"][k],obs.SITES[site]),k) for k in slots)
    result = [(d,k) for d,k in distances if d<=500.]
    obs.check(result and all(abs(k-result[0][1])<=1 for _,k in result), "unresolved station location")
    return result


def fields(r):
    clocks, day = [],[]
    for (family,_),file in sorted(r.days.items()):
        if family!="quality":
            continue
        t = np.asarray(file.layout.times)
        mask = (t>=TIMES[0])&(t<=TIMES[-1])
        if mask.any():
            clocks.extend(t[mask])
            day.append(decode(file,mask,UNITS))
    np.testing.assert_array_equal(clocks,TIMES)
    return {k:np.vstack([record[k][:,0] for record in day]).astype(float) for k in UNITS}


def intake(network, name, capacity, pool=False):
    """Traverse volume backwards using only samples no later than the measured window."""
    at,_ = canals._intake(network.geometry,name)
    groups = {k:[] for k in (["export",*UNITS] if pool else ["export"])}
    knots = []
    for (family,_),day in sorted(network.days.items()):
        if family!="nodes":
            continue
        t = np.asarray(day.layout.times)
        keep = t<=TIMES[-1]
        if not keep.any():
            break
        knots.extend(t[keep])
        raw = day.path.read_bytes()
        for k,v in groups.items():
            col = day.layout.column(k)
            v.append(col.decode(day.layout.raw(raw,col)[keep,0,at]).astype(float))
    t = np.asarray(knots)
    q = np.concatenate(groups.pop("export"))
    obs.check(np.all(np.diff(t)==900) and np.isfinite(q).all() and (q>=0.).all(), "bad pumping")
    pos = np.searchsorted(t,TIMES)
    np.testing.assert_array_equal(t[pos],TIMES)
    volume = np.cumsum(q*np.diff(t,prepend=t[0]))
    left = canal.departures(t,q,np.array([capacity]))[pos,0]
    known = volume[pos]>=capacity
    obs.check((left<=TIMES).all(),"negative residence time")
    value = {}
    for k,v in groups.items():
        data = np.concatenate(v)
        obs.check(np.isfinite(data).all(),"unsupported pool")
        value[k] = np.interp(left,t,data)
    return known,value,(TIMES-left)/3600.


@contextmanager
def private_version(region, folder, baseline, ours):
    with tempfile.TemporaryDirectory(dir=folder) as d:
        temp = Path(d)
        source = archive(ours.root,ours,temp/"donor")
        result = version_canals.derive(region,source,temp/"new",baseline.index,"ours","delta")
        yield Reach(result,ours.index,read(result/"reach.json"))


def metric(x):
    if not len(x):
        return dict(samples=0)
    return dict(samples=len(x),rms=float(np.sqrt(np.mean(x**2))),bias=float(x.mean()),
                median_abs=float(np.median(abs(x))),maximum=float(np.max(abs(x))))


def compare(x,predicted,supported,key):
    finite = np.isfinite(x)
    eligible = finite & supported
    for v in predicted.values():
        eligible &= np.isfinite(v)
    spikes = spike_flags(x,LIMITS[key][-1])
    def body(mask):
        return {k:metric((v-x)[mask]) for k,v in predicted.items()}
    blocks = [body(eligible&(np.arange(len(x))//24==b)) for b in range((len(x)+23)//24)]
    overall = body(eligible)
    verdict = {}
    for k in list(predicted)[1:]:
        incumbent = "channels" if k=="pool" else "reference"
        complete = [b for b in blocks if b[k]["samples"]>=18]
        wins = sum(b[k]["rms"]<b[incumbent]["rms"] for b in complete)
        ok = (len(complete)>=4 and wins>len(complete)/2 and
              overall[k]["rms"]<overall[incumbent]["rms"] and
              abs(overall[k]["bias"])<abs(overall[incumbent]["bias"]))
        verdict[k]=dict(against=incumbent,eligible_blocks=len(complete),better_blocks=wins,passes=ok)
    return dict(expected=len(x), valid=int(finite.sum()), common=int(eligible.sum()),
                eligible_spikes=int((spikes&eligible).sum()), all_hours=overall,
                no_spikes=body(eligible&~spikes),blocks=blocks,verdict=verdict)


def run(region,cycle,archive_dir,destination):
    info = read(archive_dir/"source.json")
    obs.check(info["code"]==obs.digest(Path(obs.__file__).read_bytes()), "changed collector")
    baseline,ours = Cycle(cycle),Cycle(cycle/"versions/ours")
    geom, group, area = canal.geometry(canals.load(region),read(region/"canals.json"))
    reference = fields(baseline.reaches["canals"])
    with private_version(region,destination.parent,baseline,ours) as variant:
        channels = fields(variant)
        obs.check(variant.geometry==baseline.reaches["canals"].geometry==geom,"different geometries")
    results = {}
    for site,name in EXPORT.items():
        values = measured(archive_dir,site,info)
        slots = next(ids for ids,s in zip(group,geom["inlets"],strict=True) if s["export"]==name)
        volumes = area[slots]*[geom["elements"][k]["end_m"] for k in slots]
        capacity = volumes.cumsum()-.5*volumes
        points = []
        for distance_m,k in locations(geom,slots,site):
            volume = float(capacity[slots.index(k)])
            old,_,_ = intake(baseline.reaches["delta"],name,volume)
            supported,pool,travel = intake(ours.reaches["delta"],name,volume,pool=site=="HRO")
            common = supported & old
            result = dict(segment=geom["elements"][k]["id"],index=k,offset_m=distance_m,
                          mid_volume_m3=volume, supported=int(common.sum()),
                          travel_h=[float(np.min(travel[common])), float(np.max(travel[common]))])
            for field in UNITS:
                predictions = dict(reference=reference[field][:,k],channels=channels[field][:,k])
                if pool:
                    predictions["pool"] = pool[field]
                result[field] = compare(values[field],predictions,common,field)
                print(site,k,field,result[field]["common"],result[field]["all_hours"],
                      result[field]["verdict"])
            points.append(result)
        results[site] = points
    eligible = all(p[k]["verdict"]["pool"]["eligible_blocks"]>=4 for p in results["HRO"] for k in UNITS)
    passes = all(p[k]["verdict"]["pool"]["passes"] for p in results["HRO"] for k in UNITS) if eligible else None
    obs.save(destination,dict(archive=info,stations=results,banks_both_metrics_and_both_cells=passes,
                          mode="pre-issue reconstruction only"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("region","cycle","archive","new_report"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    run(args.region,args.cycle,args.archive,args.new_report)
