"""Check mass closure, travel signs, station and reach comparisons from aggregates."""
from grade_projection import read
from grade_storage import changes,decision,domain,lock,omissions,pooled
from storage_flow import HERE,STUDY,NAMES,synthetic
from verify_projection import match
from grade_sections import rows


def typed(path):
    keys = ("axis","start","station","starts","method","location","period","field")
    for r in rows(path):
        for k,v in r.items():
            if not v:
                r[k] = None
            elif k in ("n","strong","opposed"):
                r[k] = int(v)
            elif k=="supported":
                r[k] = v=="True"
            elif k not in keys:
                r[k] = float(v)
        yield r


def main():
    synthetic()
    receipt = read(HERE/"receipt.json")
    lock(receipt)
    records = list(typed(HERE/"stations.csv"))
    waves = list(typed(HERE/"tides.csv"))
    controls = {(r["location"],r["period"],r["station"],r["method"]):r for r in rows(STUDY/"pooled.csv")
                if r["field"]=="discharge"}
    combined = list(pooled(records))
    for r in combined:
        if r["method"] in NAMES and r["axis"] in ("fixed","length"):
            pos = r["location"] if r["axis"]=="length" else "midpoint"
            old = controls[pos,r["period"],r["station"],r["method"]]
            assert float(old["rmse"])==r["rmse"] and r["n"]==int(old["n"]) and r["starts"]==old["starts"]
    omitted = list(omissions(records,waves))
    network = list(domain(combined))
    contrast = list(changes(omitted))
    for name,table in (("pooled",combined),("omitted",omitted),("network",network),("contrast",contrast)):
        match(table,HERE/(name+".csv"))
    assert decision(combined,contrast,network,receipt)==read(HERE/"decision.json")
    print("Verified endpoint, water balance, station, timing, location and support tests.")


if __name__=="__main__":
    main()
