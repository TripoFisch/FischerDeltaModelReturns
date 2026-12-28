"""Map independently documented positions onto original, directed channel lines."""
import hashlib
import json
import math
from pathlib import Path
import sys
import tomllib
import zipfile

import numpy as np

HERE = Path(__file__).resolve().parent
REG = HERE.parents[2]/"regions/sf-bay-delta"
ARCHIVE = HERE.parent/"bay_marsh_20261227/extract.json"


def project(xy, lon, lat):
    # Local tangent plane at the gauge, using WGS84 radii of curvature.
    phi = math.radians(lat)
    e2 = 0.00669437999014
    w = math.sqrt(1-e2*math.sin(phi)**2)
    scale = np.deg2rad([6378137*math.cos(phi)/w, 6378137*(1-e2)/w**3])
    a = (np.asarray(xy)-[lon, lat])*scale
    d = np.diff(a, axis=0)
    sizes = np.linalg.norm(d, axis=1)
    above = sizes > 0
    a, d, sizes = a[:-1][above], d[above], sizes[above]
    t = np.clip(-np.sum(a*d, axis=1)/sizes**2, 0, 1)
    dist = np.linalg.norm(a+d*t[:, None], axis=1)
    i = dist.argmin()
    frac = (sizes[:i].sum()+sizes[i]*t[i])/sizes.sum()
    return dict(cross_m=float(dist[i]), fraction=float(frac), line_m=float(sizes.sum()))


def source(archive):
    with archive.open("rb") as f:
        digest = hashlib.file_digest(f,"sha256").hexdigest()
    assert digest == json.loads(ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    with zipfile.ZipFile(archive) as z:
        geo = json.loads(z.read("geometry.json"))
    nodes = {p["id"]:[p["lon"], p["lat"]] for p in geo["nodes"]}
    sites = locations()
    points = {}
    for row, line in zip(geo["elements"], geo["lines"], strict=True):
        if len(line)<2:
            continue
        j = row["id"]
        points[j] = dict(line=line, up=row["up"], down=row["down"], length=row["end_m"],
                         up_xy=nodes[row["up"]], down_xy=nodes[row["down"]], width=row.get("width_m"))
    rank = {name: sorted(points, key=lambda j:project(points[j]["line"],*xy)["cross_m"])[:3]
            for name,xy in sites.items()}
    keep = sorted({436,437,438,439,440,441,443}.union(*rank.values()))
    out = dict(archive=digest, candidates=len(points), rank=rank, channels={j:points[j] for j in keep})
    (HERE/"lines.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8",newline="\n")


def locations():
    src = tomllib.loads((REG/"overlays.toml").read_text("utf8"))
    out = {p["site"]:[p["lon"],p["lat"]] for p in src["stations"]
           if p["site"] in {"MAL","MRZ","PCT","CSE"}}
    p = next(p for p in tomllib.loads((REG/"marsh.toml").read_text("utf8"))["station"]
             if p["id"]=="9415144")
    out["NOAA_9415144"] = [p["lon"],p["lat"]]
    return out


def evaluate():
    data = json.loads((HERE/"lines.json").read_bytes())
    assert data["archive"] == json.loads(ARCHIVE.read_bytes())["sha256"]["amber24/extract.zip"]
    out = dict(candidates=data["candidates"], sites={}, sha256={})
    for file in [Path(__file__), HERE/"lines.json", REG/"marsh.toml", REG/"overlays.toml", REG/"dsm2.toml"]:
        out["sha256"][file.name] = hashlib.sha256(file.read_bytes()).hexdigest()
    for name, xy in locations().items():
        rank = data["rank"][name]
        distances = []
        for j in rank:
            ch = data["channels"][str(j)]
            line = ch["line"]
            direct = math.dist(line[0],ch["up_xy"])+math.dist(line[-1],ch["down_xy"])
            reverse = math.dist(line[-1],ch["up_xy"])+math.dist(line[0],ch["down_xy"])
            assert direct < reverse and direct < .002
            s = project(line,*xy)
            distances.append(dict(channel=j, up=ch["up"], down=ch["down"],
                                  station_m=s["fraction"]*ch["length"], hydraulic_m=ch["length"],
                                  half_width_m=ch["width"]/2, **s))
        assert distances == sorted(distances,key=lambda x:x["cross_m"])
        out["sites"][name] = dict(xy=xy, nearest=distances)
    return out


if __name__=="__main__":
    if len(sys.argv)>1:
        source(Path(sys.argv[1]))
    print(json.dumps(evaluate(),indent=2))
