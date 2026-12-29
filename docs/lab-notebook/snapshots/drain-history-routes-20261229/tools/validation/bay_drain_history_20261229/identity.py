"""Upper bounds on island drainage area from independent node totals."""
import os
from review import read,store,receipt,HERE,OLD

LAND=OLD.parent/"land_drains"
UNITS=OLD.parents[2]/"regions/sf-bay-delta/land_units.json"


def main():
    source=read(LAND/"stations.json")
    units=read(UNITS)
    nodes=units["units"]
    total={k:sum(sum(z.values()) for z in d.values()) for k,d in nodes.items()}
    records={}; skipped={}; mapped={}
    for number,s in source["stations"].items():
        name=s["subarea_name"]
        shares={k:f for k,f in s["nodes"].items() if f>0}
        if name in mapped:assert mapped[name]==shares
        mapped[name]=shares
        if (abs(sum(shares.values())-1)>.002 or
                any(total.get(k,0)<=0 for k in shares)):
            skipped[name]=shares
            continue
        implied={k:total[k]/f for k,f in shares.items()}
        bound=min(implied.values())
        records[name]=dict(area_upper=bound,nodes={
             k:dict(area=total[k],fraction=f,upper=bound/implied[k])
             for k,f in shares.items()})
    flagged=[(s,k,v["upper"]) for s,d in records.items() for k,v in d["nodes"].items() if v["upper"]<.95]
    store("ownership",dict(sources=[source["source"],units["source"]],hashes=[
         receipt(LAND/"stations.json"),receipt(UNITS)],records=records,skipped=skipped,flagged=flagged))
    print("islands",len(records),"flags",flagged,"Upper Jones",records["60_JONES_TRACT_UPPER"])


if __name__=="__main__":main()
