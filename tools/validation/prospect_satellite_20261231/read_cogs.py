"""Fetch only a registered scene's TIFF directory and small intersecting 2-D blocks."""
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

import numpy as np
from tifffile import TiffFile

from catalog import items, url
from masks import STARTS

WEST,SOUTH,EAST,NORTH = 616200,4232700,619900,4238800
ASSETS = ("scl","green","nir")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def readpart(dest,href,start,length):
    assert 0<=start and 0<length<=2000000
    path = dest/(str(start)+"-"+str(length)+".bin")
    if not path.exists():
        end = start+length-1
        req = Request(href,headers={"User-Agent":"Sturgeon watershed research","Range":f"bytes={start}-{end}"})
        with urlopen(req,timeout=40) as response:
            assert response.geturl()==href and response.status==206
            assert response.headers["Content-Range"].startswith(f"bytes {start}-{end}/")
            content = response.read(length+1)
        assert len(content)==length
        with path.open("xb") as stream:
            stream.write(content)
        time.sleep(.15)
    data = path.read_bytes()
    assert len(data)==length
    return data


def grids(assets,band):
    a = assets[band]
    grid = int(a['gsd'])
    assert grid==(20 if band=="scl" else 10)
    assert a["proj:transform"][:6]==[grid,0,600000,0,-grid,4300020]
    bounds = (WEST-600000,4300020-NORTH,EAST-600000,4300020-SOUTH)
    assert min(bounds)>0 and max(bounds)<109800 and all(t%grid==0 for t in bounds)
    return tuple(t//grid for t in bounds)


def collect_tile(info, band, folder):
    assets = info["assets"]
    a = assets[band]
    href = a["href"]
    assert re.fullmatch(r"https://e84-earth-search-sentinel-data\.s3\.us-west-2\.amazonaws\.com/sentinel-2-c1-l2a/10/S/FH/2026/(?:8|9|10|11|12)/S2[ABC]_T10SFH_2026[0-9]{4}T[0-9]{6}_L2A/(?:SCL|B03|B08)\.tif",href)
    assert info["id"] in href and info["properties"]["proj:epsg"]==32610
    dest = folder/info["id"]/band
    dest.mkdir(mode=0o700,parents=True,exist_ok=True)
    header = readpart(dest,href,0,32768)
    x0,y0,x1,y1 = grids(assets,band)
    parts = {}
    with TiffFile(io.BytesIO(header)) as src:
        page = src.pages[0]
        assert page.is_tiled and page.samplesperpixel==1 and list(page.shape)==a["proj:shape"]
        assert page.dtype.name==a["raster:bands"][0]["data_type"]
        height,width = page.tilelength,page.tilewidth
        assert 128<=min(height,width) and max(height,width)<=2048
        across = (page.imagewidth+width-1)//width
        data = np.zeros((y1-y0,x1-x0),page.dtype)
        used = np.zeros(data.shape,int)
        for row in range(y0//height,(y1-1)//height+1):
            for col in range(x0//width,(x1-1)//width+1):
                k = row*across+col
                offset,size = page.dataoffsets[k],page.databytecounts[k]
                part = readpart(dest,href,offset,size)
                parts[str(k)] = dict(offset=int(offset),length=int(size),sha256=digest(part))
                block,indices,_ = page.decode(part,k)
                x,y = col*width,row*height
                assert indices[2:4]==(y,x)
                assert block.shape==(1,height,width,1)
                a1,b1,a2,b2 = max(y,y0),max(x,x0),min(y+height,y1),min(x+width,x1)
                inside = np.s_[a1-y0:a2-y0,b1-x0:b2-x0]
                data[inside] = block[0,a1-y:a2-y,b1-x:b2-x,0]
                used[inside] += 1
        assert np.all(used==1)
    return data,dict(url=href,header_sha256=digest(header),tiles=parts,
                     metadata=a["raster:bands"][0],hash=digest(data.tobytes()))


def candidates(folder, host):
    active = {}
    for d in STARTS:
        source = folder/(host+"-"+d+".json")
        for scene in items(source,host,d):
            t = datetime.fromisoformat(scene["properties"]["datetime"])
            assert t.date() not in active
            active[t.date()] = d,scene,source
    return [active[k] for k in sorted(active)]


def capture(folder,host="c1"):
    for day,r,path in candidates(folder,host):
        dest = folder/r["id"]
        properties = r["properties"]
        result = dict(day=day,id=r["id"],source=url(host,day),source_sha256=digest(path.read_bytes()),
                      time=properties["datetime"],tile=r["bbox"],offset_applied=properties.get("earthsearch:boa_offset_applied"),
                      epsg=properties["proj:epsg"],assets={})
        arrays = {}
        for band in ASSETS:
            arrays[band],result["assets"][band] = collect_tile(r,band,folder)
        receipt = dest/"receipt.json"
        if receipt.exists():
            assert json.loads(receipt.read_bytes())==result
        else:
            with (dest/"window.npz").open("xb") as f:
                np.savez(f,**arrays)
            receipt.write_text(json.dumps(result,indent=2)+"\n")
        print(r["id"],"verified",flush=True)


if __name__=="__main__":
    capture(Path(sys.argv[1]))
