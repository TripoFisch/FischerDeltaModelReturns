"""Audit Cache Slough's observation support on the six already open hydraulic periods."""
from collections import Counter
import json
from pathlib import Path
import sys
import zipfile
import pickle

import h5py
import numpy as np
import shapely as sh

from common_water import DATES, STATIONS, FT, CFS
from common_grade import obs
from control import DAYS, ARCHIVE, W, CASES, origin, digest
from fdmr_plugins.dsm2.operated_quality import clock_of
from gate_check import write
from locations import utm
from trace_spur import axes
from overtop import wetted
from optics import currents,directions
from pressure_terms import resolve
from fdmr_adapters.cdec import MISSING,to_utc
from ryfer import URI

FOLDER = Path(__file__).resolve().parent.parent
ORIGINAL = FOLDER/"fork_downstream_20261231"
SHIFTS = (0,-1,1,-4,4)
SITES = ("RYF","MIR","SGG","SUT","SSS")
SECONDS = 900


def read(p):
    return json.loads(p.read_bytes())


def position(private,archive):
    page = private/"down-src/RYF.html"
    record = read(ORIGINAL/"receipt.json")
    station = record["stations"]["RYF"]
    assert station["metadata_sha"]==digest(page)
    assert digest(archive)==record["archive"]
    alternate = private/"ryer/site.json"
    assert digest(alternate)=="933cb2a62b46436a08ea3ab00655d7d57279f221707ca68bc4895457b464f965"
    source = read(alternate)
    info = source["properties"]
    assert info["monitoring_location_number"]=="11455385"
    assert "CACHE SLOUGH AB RYER ISLAND FERRY" in info["monitoring_location_name"]
    assert info["time_zone_abbreviation"]=="PST" and info["uses_daylight_savings"]=="N"
    assert info["vertical_datum"]=="NAVD88"
    lines = axes(archive)
    mapped = {}
    for label,coords in (("cdec",station["coordinates"]),("usgs",source["geometry"]["coordinates"])):
        p = sh.Point(utm(*coords))
        a,b = sorted(lines,key=lambda j:lines[j].distance(p))[:2]
        assert a==398
        reach = lines[a]
        mapped[label] = dict(coordinates=coords,channel=a,offset_m=float(reach.distance(p)),
                             fraction=float(reach.project(p)/reach.length),length_m=float(reach.length),
                             next_reach=b,next_offset_m=float(lines[b].distance(p)))
    # The older receipt chose the reach from raw line ordering. Confirm orientation here.
    previous = station["options"][0]
    assert previous["upstream"]==316 and previous["downstream"]==350
    np.testing.assert_allclose(mapped["cdec"]["fraction"],previous["fraction"],atol=1.e-9,rtol=0.)
    separation = np.linalg.norm(np.subtract(utm(*mapped["cdec"]["coordinates"]),utm(*mapped["usgs"]["coordinates"])))
    assert separation<35.
    with zipfile.ZipFile(archive) as zf:
        layout = json.loads(zf.read("geometry.json"))
    endpoints = [dict(channel=r["id"],up=r["up"],down=r["down"]) for r in layout["elements"]
                 if {r["up"],r["down"]}&{316,350}]
    return dict(sources=mapped,usgs=URI,usgs_sha256=digest(alternate),cdec=digest(page),map=digest(archive),
                station_distance_m=float(separation),endpoints=endpoints,clock="PST",uses_dst=False,
                elevation_reference=info["vertical_datum"])


def examine(day,t,private):
    source = private/("down-src/"+DATES[day]+".json" if day in DATES else "transfer-src/"+day+"-down.json")
    marks,flags = Counter(),Counter()
    keys = set()
    units = {20:"CFS",21:"FT/SEC",1:"FEET"}
    for row in read(source):
        if row["stationId"]!="RYF":
            continue
        code = row["SENSOR_NUM"]
        assert row["units"]==units[code] and row["durCode"]=="E"
        assert row["date"]==row["obsDate"]
        ts = to_utc(row["date"])
        if ts<t[0] or ts>t[-1]:
            continue
        assert ts%900==0 and (code,ts) not in keys
        keys.add((code,ts))
        flag = (row["dataFlag"] or "").strip()
        bad = row["value"] is None or row["value"] in MISSING
        if flag or bad:
            flags[str(code)+"_"+(flag or "missing")]+=1
        marks[code]+=1
    return dict(page=digest(source),stamps=dict(marks),absent={k:len(t)-marks[k] for k in units},flags=dict(flags))


def estimates(a,x,day,clock,raw,model):
    # Compare in the native reported orientation. Negation is a rejection test, never a calibration.
    centered = a=="stage"
    ok = np.isfinite(raw)
    if ok.sum()<1008 or not (ok[:672].any() and ok[672:].any()):
        return
    protect = ok.copy()
    protect[:4] = protect[-4:] = False
    for limit,support in (("full",ok),("common",protect)):
        times = clock[support]
        y = raw[support]
        for method,record in model.items():
            for k in ((0,) if limit=="full" else SHIFTS):
                sample = np.roll(record,-k)[support]
                assert np.isfinite(sample).all()
                d = resolve(times,y,sample,centered)
                rev = y+sample
                if centered:
                    rev -= rev.mean()
                yield dict(day=day,site=x,field=a,method=method,mask=limit,
                           model_minutes=k*15,n=len(y),rms=d["rmse"],bias=d["bias"],
                           reversed_rms=np.sqrt(np.mean(rev*rev)),
                           clock_lag_h=d["model_late_hours"],swing=d["measured_twice_daily"],
                           projected_swing=d["model_twice_daily"])


def recent_day(day,measured,predictions):
    for method,values in predictions.items():
        good = np.isfinite(measured)
        observations = np.where(good,measured,0.)
        estimates = np.where(good,values,0.)
        def sums(x):
            return np.convolve(x,np.ones(100),"valid")
        n = sums(good)
        valid = (n>=90)&good[99:]
        means = (sums(estimates)-sums(observations))[valid]/n[valid]
        delta = (estimates-observations)[99:][valid]
        tides = delta-means
        if len(means):
            yield dict(day=day,method=method,n=len(means),full=np.sqrt(np.mean(delta**2)),
                       last_25h=np.sqrt(np.mean(means**2)),tides=np.sqrt(np.mean(tides**2)),
                       cross_term=2.*np.mean(tides*means))


def hydrodynamic(day,archive,geo,clock,records,labels):
    assert day in DAYS
    file = (W if day=="11-19" else W/day)/"network.pickle"
    assert digest(file)==CASES[day]["water_sha256"]
    with file.open("rb") as stream:
        g,w,channels,z = pickle.load(stream)
    ticks = clock_of(g,w)
    points = np.searchsorted(ticks,clock)
    np.testing.assert_array_equal(ticks[points],clock)
    k = g.channel_ids.index(398)
    assert [g.node_ids[i[k]] for i in (g.net.up,g.net.down)]==[316,350]
    q = w.flow[points,k].astype(float)
    level = z[k][points].astype(float)[:,[0,-1]]
    path = archive/ARCHIVE
    rows = slice(origin(path,clock[:1]),origin(path,clock[-1:])+1,3)
    with h5py.File(path,"r") as f:
        assert f["hydro/geometry/channel_number"][k]==398
        ref_q = f["hydro/data/channel flow"][rows,k,:].astype(float)*CFS
        ends = f["hydro/geometry/channel_bottom"][:,k]*FT  # retain archived bed precision
        ref_z = f["hydro/data/channel stage"][rows,k,:].astype(float)*FT+ends[None]
    results = {}
    for shift,fraction in (("cdec",geo["sources"]["cdec"]["fraction"]),
                           ("alternate_position",geo["sources"]["usgs"]["fraction"]),
                           ("upstream",0.),("downstream",1.)):
        def project(a):
            return a[:,0]*(1.-fraction)+a[:,1]*fraction
        for key,discharge,stage in (("base",q,level),("dsm",ref_q,ref_z)):
            pair = np.column_stack([project(discharge),project(stage)])
            variant = key if shift=="cdec" else key+"_"+shift
            if shift=="cdec":
                np.testing.assert_allclose(pair,records[key][:,list(STATIONS).index("RYF")],atol=1.e-10,rtol=1.e-10)
            results[variant] = pair
    results["dsm_weighted"] = records["weighted"][:,list(STATIONS).index("RYF")]
    points = channels[k][4]
    f = geo["sources"]["cdec"]["fraction"]
    elevation = results["base"][:,1]
    x = f*(len(points)-1)
    j = int(x)
    area = wetted(points[j],elevation)*(1-(x-j))+wetted(points[j+1],elevation)*(x-j)
    labels.update(section_count=len(points),length_m=float(channels[k][2]),stage_projection_fraction=f)
    return results,area


def ratio(day,q,z,v,area,labels):
    known,strong,conflict = directions(q,v)
    labels.update(confirmed=int(strong.sum()),conflicts=int(conflict.sum()),
                  zero_velocity=int((known&(v==0.)).sum()),zero_flow=int((known&(q==0.)).sum()),
                  valid=int(known.sum()),week1=int(known[:672].sum()),week2=int(known[672:].sum()),
                  biggest_gap_h=float(np.diff(np.flatnonzero(np.r_[True,known,True])).max()-1)/4.)
    if known.sum()<1008 or min(known[:672].sum(),known[672:].sum())<1:
        return
    for regime,good in (("all",strong),("upstream",strong&(q<0)),("downstream",strong&(q>0)),
                        ("low",strong&(z<np.nanmedian(z))),("high",strong&(z>=np.nanmedian(z)))):
        count = int(good.sum())
        if count<48:
            continue
        implied = q[good]/v[good]
        candidate = area[good]
        a,b,c = np.quantile(implied,[.05,.5,.95])
        yield dict(day=day,regime=regime,n=count,implied_p05=a,implied_median=b,implied_p95=c,
                   modeled_median=np.median(candidate),relative=np.median(candidate/implied),
                   flow_rms=np.sqrt(np.mean(q[good]**2)),velocity_rms=np.sqrt(np.mean(v[good]**2)))


def run(private,lab,base,archive,reference,out):
    spatial = position(private,archive)
    details = {}
    errors,areas,averages = [],[],[]
    for d in DAYS:
        f = reference/(d+".npz")
        assert digest(f)==read(reference/"receipt.json")[d]["predictions"]
        with np.load(f,allow_pickle=False) as z:
            t = z["t"]
            records = {k:z[k] for k in ("base","dsm","weighted")}
        assert np.all(np.diff(t)==SECONDS)
        truth,_ = obs(d,t,private,lab)
        v = currents(d,t,private)["RYF"]
        q,h = truth["RYF"].T
        meta = examine(d,t,private)
        results,section = hydrodynamic(d,base,spatial,t,records,meta)
        areas.extend(ratio(d,q,h,v,section,meta))
        averages.extend(recent_day(d,q,{key:series[:,0] for key,series in results.items()}))
        for s in SITES:
            j = list(STATIONS).index(s)
            for index,field in enumerate(("discharge","stage")):
                models = {k:b[:,j,index] for k,b in records.items() if k!="weighted"}
                if s=="RYF":
                    models = {k:b[:,index] for k,b in results.items()}
                errors.extend(estimates(field,s,d,t,truth[s][:,index],models))
        details[d] = meta
    out.mkdir(mode=0o700)
    (out/"sources.json").write_text(json.dumps(dict(section=spatial,checks=details),indent=2,allow_nan=False)+"\n")
    for name,data in (("area",areas),("paired",errors),("averages",averages)):
        write(out/(name+".csv"),data)


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
