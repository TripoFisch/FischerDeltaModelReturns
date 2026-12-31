"""Locate independently listed gauges on directed reaches, using UTM zone 10."""
from pathlib import Path
import json
import re
import sys
import zipfile

import numpy as np
from pyproj import Transformer
import shapely as sh

from get_downstream import SITES
from get_meter import sha
from shear_score import X
from fork_project import DATES
from generate_layers import CHECK


ARCHIVE = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
utm = Transformer.from_crs(4326,26910,always_xy=True).transform


def locations(source,archive):
    assert sha(archive)==ARCHIVE
    with zipfile.ZipFile(archive) as z:
        g = json.loads(z.read("geometry.json"))
    points = {v["id"]:np.array(utm(v["lon"],v["lat"])) for v in g["nodes"]}
    axes = {}
    for row,line in zip(g["elements"],g["lines"],strict=True):
        if len(line)<2:
            continue
        planar = np.array(utm(*np.array(line).T)).T
        start = points[row["up"]]
        if np.linalg.norm(planar[-1]-start)<np.linalg.norm(planar[0]-start):
            planar = planar[::-1]
        axes[row["id"]] = row,sh.LineString(planar)
    stations = {}
    prior = json.loads(CHECK.read_bytes())["cases"]
    for site in SITES:
        page = source/(site+".html")
        text = " ".join(re.sub(r"<[^>]+>"," ",page.read_text()).split())
        assert "Station ID "+site in text
        lon,lat = [float(re.search(k+" (-?[.0-9]+)",text).group(1)) for k in ("Longitude","Latitude")]
        p = sh.Point(utm(lon,lat))
        ids = sorted(axes,key=lambda c:axes[c][1].distance(p))
        choices = []
        for c in ids[:3]:
            row,axis = axes[c]
            widths = []
            for day,label in DATES.items():
                path = X/"turnerfork"/(day+".npz")
                assert sha(path)==prior[label]["field"]
                with np.load(path,allow_pickle=False) as data:
                    j = list(data["codes"]).index(c)
                    widths.append(float(data["width"][j]))
            choices.append(dict(code=c, upstream=row["up"],downstream=row["down"],
                                length=axis.length, distance=p.distance(axis), fraction=axis.project(p)/axis.length,
                                width_min=min(widths),width_max=max(widths)))
        stations[site] = dict(coordinates=[lon,lat],options=choices,metadata_sha=sha(page))
    return dict(archive=ARCHIVE,stations=stations)


if __name__=="__main__":
    print(json.dumps(locations(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
