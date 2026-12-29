"""Summarize widths and uncertainty without choosing a hydraulic modification."""
import json
import numpy as np
from marsh import HERE,save,sha
from western_tiles import WORK


def main():
    data=json.loads((HERE/"western-links.json").read_bytes())
    locations=json.loads((WORK/"west-landmarks.json").read_bytes())
    assert all(sha(WORK/v["file"])==v["sha256"] for v in locations.values())
    summary={}
    for k,r in data["results"].items():
        d=summary[k]=dict(reason=r["hypothesis"],stage_support=r["stage_support"])
        for key,t in r["transects"].items():
            row=d[key]={}
            for z,m in t["summary"].items():
                v=[s["levels"][z] for s in t["sections"] if s["levels"][z]]
                y=row[z]=dict(coverage=m["fraction"],observed=m.get("width_m"),modeled=m.get("modeled_m"),
                              median_ratio=m.get("ratio"))
                if v:
                    # Marginal bank width between +1 and +1.5 m tests
                    # above-water storage without assigning submerged depth.
                    y["typical_lowest_m"]=np.median([a["lowest_m"] for a in v])
            paired=[s["levels"] for s in t["sections"] if s["levels"]["1.5"] and s["levels"]["1.0"]]
            surf=lambda x,y:.5*(x+y)*.5
            model=np.array([surf(s["1.5"]["modeled_m"],s["1.0"]["modeled_m"]) for s in paired])
            seen=np.array([surf(s["1.5"]["width_m"],s["1.0"]["width_m"]) for s in paired])
            row["paired_band"]=dict(support=len(paired),median_area_ratio=np.median(seen/model),
                                    median_area_delta_m2=np.median(seen-model))
            print(k,key,round(np.median(seen/model),3),round(np.median(seen-model),2),
                  row["0.5"]["coverage"])
    save("western-banks.json",dict(places=locations,areas=summary))


if __name__=="__main__":
    main()
