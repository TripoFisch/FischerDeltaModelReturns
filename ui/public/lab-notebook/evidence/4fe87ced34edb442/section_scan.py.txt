"""Screen storage, friction, withheld cuts and uncertain measuring positions separately."""
from pathlib import Path
import json
import sys

import numpy as np

from gate_check import write
from mesh_geometry import (CHANNELS,CLOCK,QUERY,REFERENCE,SURVEY,cuts,digest,fixed,
                           mapping,quadrature,resistance,surveys,topology,values)


def at(line,x):
    return float(np.interp(x,np.linspace(0.,1.,len(line)),line))


def summary(site,variants,data):
    for h in QUERY:
        for key,(n,sections) in variants.items():
            profile = values(sections,h)
            drag = resistance(profile,n)
            weights = quadrature(len(sections))
            for name in sorted({r["method"] for r in data}):
                wet = cuts(data,h,name)
                support = np.array([float(r["span_m"]) for r in wet])
                fraction = np.array([float(r["fraction"]) for r in wet])
                info = dict(site=site,stage=h,variant=key,survey=name,n=len(wet),
                            coverage=support.sum()/float(wet[0]["plan_length_m"]),roughness=n)
                for field,magnitude in zip(("width","area","perimeter","drag"),(*profile,drag),strict=True):
                    measured = np.array([float(row[field]) for row in wet])
                    projected = np.array([at(magnitude,z) for z in fraction])
                    info[field] = weights@magnitude
                    info[field+"_survey"] = np.average(measured,weights=support)
                    info[field+"_paired"] = np.average(projected,weights=support)
                    info[field+"_rmse"] = np.sqrt(np.average((measured-projected)**2,weights=support))
                yield info


def screening(site,variants,data,points):
    positions = {(r["agency"],a):float(r[k]) for r in points
                 for a,k in (("primary","line_fraction"),("aerial","photo_fraction"))}
    for row in data:
        if row["location"]=="transect" or row["method"] not in ("primary","aerial"):
            continue
        h,x = float(row["water_m"]),float(row["fraction"])
        if row["location"]=="midpoint":
            assert abs(x-.5)<1.e-12  # projected metric line retained at machine precision
        else:
            assert abs(x-positions[row["location"],row["method"]])<1.e-12
        margin = None
        if row["status"]=="wet":
            offset = float(row["lateral_m"])
            margin = min(offset-float(row["minimum"]),float(row["maximum"])-offset)
            assert bool(margin>=0.)==(row["inside"]=="True")
        for k,(n,sections) in variants.items():
            profile = values(sections,h)
            yield dict(site=site,level=h,variant=k,position=row["location"],map=row["method"],
                       fraction=x,margin=margin,uncertain=margin is None or margin<=10.,
                       measured_area=row["area"],model_area=at(profile[1],x),
                       measured_drag=row["drag"],model_drag=at(resistance(profile,n),x))


def missing(site,variants,held):
    for mode,(n,sections) in variants.items():
        model = values(sections,REFERENCE)
        for term,estimate in (("area",model[1]),("drag",resistance(model,n))):
            measured = np.array([float(r[term]) for r in held])
            prediction = np.array([at(estimate,float(r["fraction"])) for r in held])
            diff = prediction-measured
            yield dict(site=site,variant=mode,field=term,n=len(measured),
                       measured=float(measured.mean()),model=float(prediction.mean()),bias=float(diff.mean()),
                       rmse=float(np.mean(diff**2)**.5),mae=float(abs(diff).mean()))


def create(base,out):
    net = fixed(base)
    identity,summary_rows,positions,validation = {},[],[],[]
    for site in CHANNELS:
        meta = topology(net,site)
        data = surveys(site)
        interior = cuts(data)
        assert len(interior)=={"SUT":9,"SSS":38}[site]
        train = [r for j,r in enumerate(interior) if (j+1)%3]
        reserve = [r for j,r in enumerate(interior) if not (j+1)%3]
        applied,proof = mapping(net,site,interior)
        blind,trial = mapping(net,site,train)
        identity[site] = dict(main=proof,validation=trial,topology=meta)
        summary_rows.extend(summary(site,applied,data))
        positions.extend(screening(site,applied,data,meta["candidates"]))
        validation.extend(missing(site,blind,reserve))
    sources = {name:digest(SURVEY/name) for name in ("evidence.json","normal.csv","coordinates.csv")}
    inputs = dict(mapping=sources,clock=digest(CLOCK/"receipt.json"),arms=identity)
    out.mkdir(mode=0o700)
    (out/"checks.json").write_text(json.dumps(inputs,indent=2,allow_nan=False)+"\n")
    write(out/"sections.csv",summary_rows)
    write(out/"positions.csv",positions)
    write(out/"withheld.csv",validation)
    print("Screened both hydraulic meshes, endpoints and geometric profiles.")


if __name__=="__main__":
    create(*(Path(a) for a in sys.argv[1:]))
