"""Report the map contacts in both previously registered placement scenarios."""
import json
from zipfile import ZipFile
import numpy as np
from bradmoor import load_footprint, IN
from marsh import save, HERE


def main():
    contacts=json.loads((HERE/"map-contacts.json").read_bytes())
    survey=json.loads((HERE/"map-survey.json").read_bytes())
    rim,at,utm=load_footprint()
    with ZipFile(IN/"extract.zip") as z:
        river=json.loads(z.read("geometry.json"))
    nodes={int(r["id"]):np.array(utm.transform(r["lon"],r["lat"])) for r in river["nodes"]}
    rows=[]
    print("contacts",len(contacts))
    for ref in contacts:
        if ref["group"]!="mud" or ref["erosion_m"]!=5 or not ref["inner_40m"] or ref["span_m"]<5:
            continue
        pt=np.array([ref["x"],ref["y"]])
        row=dict(ref=ref)
        delta=lambda xy: np.linalg.norm(pt-xy)
        row["other_masks"]=[{"label":it["group"],"erosion_m":it["erosion_m"],"span_m":it["span_m"],"deep":it["inner_40m"]} for it in contacts
                            if delta(np.array([it["x"],it["y"]]))<=15]
        row["nodes_m"]={k:delta(nodes[k]) for k in (406,409,410)}
        for k,v in survey["spots"].items():
            row[k+"_m"]=[delta(np.array([p["x"],p["y"]])) for p in v]
        print(round(ref["lon"],5),round(ref["lat"],5),{n:round(d) for n,d in row["nodes_m"].items()},
              [round(d) for d in row["rim_m"]],[round(d) for d in row["north_m"]])
        rows.append(row)
    save("map-comparison.json",rows)


if __name__=="__main__":
    main()
