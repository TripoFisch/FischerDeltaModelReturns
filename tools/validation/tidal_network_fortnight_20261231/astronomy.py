"""Add future NOAA astronomical times to a private copy only."""
from contextlib import closing
from pathlib import Path
import os
import tomllib
import sys
import json
import shutil
import time
from fdmr_store import Store
from fdmr_adapters.noaa_tides import NoaaTidesAdapter

ROOT = Path(__file__).resolve().parents[3]


def extend(store, log):
    sites = {}
    for p in sorted((ROOT/"regions").glob("*/tidal.toml")):
        net = tomllib.loads(p.read_text())
        sea = {j["stage"]["site"] for j in net["junctions"] if "stage" in j}
        sources = tomllib.loads((p.parent/"region.toml").read_text()).get("stations", [])
        for s in sources:
            if s["source"] == "noaa-tides" and s["site"] in sea:
                sites[s["site"]] = s
    info = {}
    for site,s in sites.items():
        key = ("noaa-tides",site,"tide_prediction")
        last = store.latest(*key)[0]
        now = store.latest("noaa-tides",site,"water_level")[0]
        stop = now+16*86400
        if last >= stop:
            info[site] = dict(through=last)
            continue
        try:
            with closing(Store()) as temp:
                NoaaTidesAdapter(temp).fetch_predictions(site,last+900,stop,datum=s.get("datum","MLLW"),
                    api_datum=s.get("api_datum"),offset_m=float(s.get("datum_offset_m",0)))
                after = temp.values(*key,last+1,stop+901,present=True)
            if not after or after[0].t!=last+900 or after[-1].t<stop or any(
                    b.t-a.t!=900 for a,b in zip(after,after[1:])):
                raise ValueError("Missing tide times")
            assert store.unit(*key) == "m"
            store.put_values(*key,"m",after)
            info[site] = dict(through=after[-1].t, prior=last, appended=len(after))
        except Exception as exc:
            info[site] = dict(failure=type(exc).__name__, message=str(exc)[:135])
        log.write_text(json.dumps(info,indent=2)+"\n")
        time.sleep(.5)
    print(len(sites), {k:v for k,v in info.items() if "failure" in v})


if __name__=="__main__":
    os.umask(0o077)
    src,trial = map(Path,sys.argv[1:])
    trial.mkdir()
    path=trial/"fdmr.sqlite"
    shutil.copyfile(src,path)
    with closing(Store(path)) as store:
        extend(store,trial/"tides.json")
