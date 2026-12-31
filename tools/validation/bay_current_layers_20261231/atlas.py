"""Fetch the BlueTopo product only for the local instrument locations."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import sqlite3
import sys
import time
from urllib.request import Request,urlopen

from profiles import SITES

BUCKET="https://noaa-ocs-nationalbathymetry-pds.s3.amazonaws.com/BlueTopo/"
SCHEME="BlueTopo_Tile_Scheme_20261230_180411"
CATALOG=BUCKET+"_BlueTopo_Tile_Scheme/"+SCHEME+".gpkg"
SCHEME_SHA="34400816df4f34494b6b3c6c8753293b520f334965d7a84abbb03b29953fe1a8"


def download(url,path,limit,expected):
    assert url.startswith(BUCKET)
    if not path.exists():
        time.sleep(.75)
        req=Request(url,headers={"Range":f"bytes=0-{limit-1}","Accept-Encoding":"identity"})
        with urlopen(req,timeout=60) as r:
            payload=r.read(limit+1)
        if len(payload)>limit or sha256(payload).hexdigest()!=expected:
            raise ValueError(f"{path.name}: failed size or SHA-256 check")
        with path.open("xb") as out:
            out.write(payload)
    assert path.stat().st_size<=limit and sha256(path.read_bytes()).hexdigest()==expected
    return dict(source=url,bytes=path.stat().st_size,sha256=expected,
                retrieved_utc=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())


def get(folder):
    catalog=folder/(SCHEME+".gpkg")
    provenance={"catalog":download(CATALOG,catalog,8000000,SCHEME_SHA),"tiles":{}}
    rows={}
    with sqlite3.connect(catalog.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as c:
        for k in SITES:
            s=json.loads((folder/(k+".json")).read_bytes())["stations"][0]
            x,y=s["lng"],s["lat"]
            # A bounded box, within approximately a kilometre of the instrument.
            query=f"""SELECT a.tile,a.GeoTIFF_Link,a.GeoTIFF_SHA256_Checksum,a.RAT_Link,
                      b.minx,b.maxx,b.miny,b.maxy,a.Delivered_Date FROM {SCHEME} a
                      JOIN rtree_{SCHEME}_geom b ON b.id=a.fid
                      WHERE b.minx<=? AND b.maxx>=? AND b.maxy>=? AND b.miny<=?
                      AND a.Resolution='4m' AND a.UTM='10'"""
            for row in c.execute(query,(x+.012,x-.012,y-.009,y+.009)):
                rows[row[0]]=row
    assert 0<len(rows)<=8
    budget=92_000_000
    for key,row in sorted(rows.items()):
        name,url,digest,table,x0,x1,y0,y1,delivered=row
        assert url.startswith(BUCKET+name+"/") and len(digest)==64
        p=folder/(key+".tiff")
        meta=download(url,p,min(28_000_000,budget),digest.lower())
        budget-=meta["bytes"]
        provenance["tiles"][key]=dict(**meta,table=table,extent=[x0,x1,y0,y1],delivered=delivered)
        print(key,meta["bytes"],flush=True)
    with (folder/"atlas.json").open("x") as f:
        json.dump(provenance,f,indent=2)


if __name__=="__main__":
    get(Path(sys.argv[1]))
