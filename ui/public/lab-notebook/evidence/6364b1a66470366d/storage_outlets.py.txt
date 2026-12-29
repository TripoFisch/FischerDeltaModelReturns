"""Position all realized outlets, even those lacking a pool-water polygon."""
import json
from zipfile import ZipFile
from shapely.geometry import Point
from storage_inventory import geometry,IN
from marsh import HERE,CASES,save,sha


def main():
    f=HERE/"storage-inventory.json"
    records=json.loads(f.read_bytes())
    utm,b,m=geometry()
    with ZipFile(IN/"extract.zip") as z:
        nodes={e["id"]:Point(*utm.transform(e["lon"],e["lat"])) for e in json.loads(z.read("geometry.json"))["nodes"]}
    result={}
    for c in CASES:
        old=records[c]
        assert old["archive_matches"]
        assert not old["local"]["reservoir_connection"]
        assert old["local"]["boundary_flow"]==[]
        assert len(old["nearby"])==13
        assert len(old["local"]["source_flow"])==26
        assert all(q["name"].startswith("dicu") for q in old["local"]["source_flow"])
        assert all(v["bradmoor_distance_m"]>10000 and v["montezuma_mouth_m"]>10000
                   for v in old["expanded"]["ground"].values())
        here=result[c]={}
        for key,r in old["pools"].items():
            assert not r["common"]
            pts=r["links"]
            assert pts
            here[key]={u:dict(bradmoor_m=nodes[u].distance(b),mouth_m=nodes[u].distance(m)) for u in pts}
    save("storage-outlets.json",dict(inventory=sha(f),map_sha256=sha(IN/"extract.zip"),outlets=result))
    for h in ("bradmoor_m","mouth_m"):
        print(h,min((v[h],k,u) for k,q in result["nov19"].items() for u,v in q.items()))


if __name__=="__main__":
    main()
