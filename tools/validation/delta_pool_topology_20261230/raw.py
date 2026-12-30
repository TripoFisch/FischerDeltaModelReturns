import json,sys
from pathlib import Path
from fdmr_adapters import osm,nhd
from fdmr_runner import pool_water as pw
from get_public import elements

def sources(rg,private):
    for pool,src in elements(rg).items():
        if "osm" in src:
            edges=[]
            for key in src["osm"]:
                path=private/(key.replace("/","-")+".xml")
                edges.extend(osm.outline_api(key,get=lambda *a,**kw:path.read_bytes()))
        elif "nhd_at" in src:
            _,edges=nhd.waterbody_at(src["nhd_at"]["lon"],src["nhd_at"]["lat"],
                                      get=lambda url:json.loads((private/"liberty.json").read_bytes()))
        else:
            centres,size,close,_=pw.cells_of(rg,src)
            edges=pw.cells_outline(centres,size,close=close)
        yield pool,edges

if __name__=="__main__":
    rg,private=map(Path,sys.argv[1:])
    old=json.loads((rg/"pool_water.json").read_bytes())["pools"]
    for key,edges in sources(rg,private):
        points,area=pw.points(edges)
        orig=old[key]
        print(key,"points",len(orig["points"]),len(points),orig["points"]==list(map(list,points)),"area",orig["area_m2"],round(area),"rdp",sorted(orig["outline"])==sorted(r for r in (pw.simplify(list(e)) for e in edges) if len(r)>=3),flush=True)
