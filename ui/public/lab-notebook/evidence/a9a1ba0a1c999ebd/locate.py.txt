"""Check the independently configured map locations without reassigning stations by skill."""
import json
from pathlib import Path
import sys
from fdmr_geo import nearest_on_line
from fdmr_runner import overlays
from read_thermometers import ROOT, SITES, digest


def map_check(path):
    g = json.loads(path.read_bytes())
    stations = {s['site']: s for s in overlays.load(ROOT / 'regions/sf-bay-delta')['stations']}
    result = dict(map_sha256=digest(path), sites={})
    for site, cid in SITES.items():
        st = stations[site]
        p = st["lon"], st["lat"]
        distances = {e['id']: nearest_on_line([tuple(q) for q in line], p)[2]
                     for e, line in zip(g["elements"], g["lines"], strict=True)}
        nearest = min(distances, key=distances.get)
        length = next(e['end_m'] - e['start_m'] for e in g['elements'] if e['id'] == cid)
        result['sites'][site] = dict(channel=cid, reach_m=length, lon=p[0], lat=p[1],
                                     distance_m=distances[cid], nearest=nearest, closest_m=distances[nearest])
    return result


if __name__ == "__main__":
    print(json.dumps(map_check(Path(sys.argv[1])), indent=2))
