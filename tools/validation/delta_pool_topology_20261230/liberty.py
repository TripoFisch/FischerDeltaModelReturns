import json,sys
from pathlib import Path
from fdmr_adapters import nhd
from get_public import elements
rg=Path(sys.argv[1])
lib=elements(rg)["liberty"]["nhd_at"]
saved=Path(sys.argv[2])/"liberty.json"
def save(url):
    data=nhd.get_json(url)
    if data.get("features"):
        with saved.open("x") as out:
            json.dump(data,out)
    return data
if not saved.exists():
    _,rings=nhd.waterbody_at(lib["lon"],lib["lat"],get=save)
    print(len(rings),sum(map(len,rings)))
