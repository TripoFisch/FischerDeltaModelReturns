"""Cross-check visible optical paths using the already frozen measurements only."""
import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"prospect_satellite_20261231"


def paths():
    path = PRIOR/"paths.csv"
    catalog = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            key = (r["site"],r["time"],r["translation"])
            assert r["method"] not in catalog.setdefault(key,{})
            catalog[key][r["method"]] = r
    rows = []
    for site,time,translation in sorted(catalog):
        if translation!="fixed":
            continue
        evidence = []
        for shift in ("fixed","east","north","west","south"):
            stamps = catalog[site,time,shift]
            a,b = stamps["scene"],stamps["green"]
            valid = a["use"]==b["use"]=="True"
            joint = valid and a["adjacent"]==b["adjacent"]=="True"
            evidence.append((valid,joint))
        valid,joint = evidence[0]
        rows.append(dict(site=site,time=time,eligible=valid,visible=joint if valid else "",
                         shifts_valid=sum(a for a,b in evidence[1:]),
                         shifts_visible=sum(b for a,b in evidence[1:])))
    assert len(rows)==88
    return rows,hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    rows,stamp = paths()
    print("Path table",stamp)
    file = HERE/"visible.csv"
    if file.exists():
        with file.open() as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in rows]
    else:
        with file.open("x") as s:
            writer = csv.DictWriter(s,fieldnames=rows[0],lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    for name in ("northern","southern","internal","spur"):
        print(name,[(r["time"][:10],r["shifts_visible"]) for r in rows if r["site"]==name and r["visible"]])


if __name__=="__main__":
    main()
