"""Compare branch signs and upstream flow bands using the newly paired public pages."""
import json
from pathlib import Path
import re
import sys

import numpy as np

from gate_check import budget, confirm, discharge, inputs, mean, rms, write
from get_inflow import STATIONS, sources, sha, DATES
import meter_audit


HERE = Path(__file__).resolve().parent
IDENTITY = {"FPT":"SACRAMENTO RIVER AT FREEPORT", "SDC":"DELTA CROSS CHANNEL", "GES":"BELOW GEORGIANA SLOUGH"}


def observe(folder, label, t):
    # Reuse the original event parser with the new station allow-list.
    previous = meter_audit.SITES
    try:
        meter_audit.SITES = STATIONS
        return meter_audit.parse(json.loads((folder/(label+".json")).read_bytes()), t)
    finally:
        meter_audit.SITES = previous


def paired(x, y, level=False):
    same = np.isfinite(x+y)
    delta = (x-y)[same]
    avg = mean(delta)
    if level and len(delta):
        delta = delta-avg
    return dict(n=int(same.sum()), rmse=rms(delta), mean=avg, sd=rms(delta-avg) if len(delta) else None)


def control(label, series, original, records):
    for s in STATIONS:
        z, q, v = (records[s,k] for k in (1,20,21))
        good = np.isfinite(v+q) & (abs(q)>5.) & (abs(v)>.05)
        for j,(name,y) in enumerate((("discharge",q), ("stage",z))):
            old = original[s][:,j]
            valid = np.isfinite(y+old)
            diff = abs(y-old)[valid]
            yield dict(start=label, station=s, field=name, method="old_observations", pairs=int(valid.sum()),
                       changes=int((diff>1.e-6).sum()), absolute_max=float(diff.max()) if len(diff) else None,
                       strong=int(good.sum()) if not j else None, disagree=int(((q*v<0) & good).sum()) if not j else None,
                       **paired(old,y))
            for m,x in series.items():
                k = list(original).index(s)
                yield dict(start=label,station=s,field=name,method=m,pairs=None,changes=None,absolute_max=None,
                           strong=None,disagree=None,**paired(x[:,k,j],y,bool(j)))


def reversal(label, all_q, strong):
    common = strong["SUT"] & strong["SSS"] & np.isfinite(all_q["measured"]["SDC"])
    for m,x in all_q.items():
        a,b,c = (x[s] for s in ("SUT","SSS","SDC"))
        valid = common & (abs(a)>5) & (abs(b)>5) & (abs(c)>5)
        row = dict(start=label,method=m,n=int(common.sum()),slack=int((common & ~valid).sum()))
        for ka,i in (("SUTup", a < 0), ("SUTdown", a > 0)):
            for kb,j in (("SSSup",b < 0), ("SSSdown", b > 0)):
                for kc,k in (("SDCup", c < 0), ("SDCdown", c > 0)):
                    row[ka+"_"+kb+"_"+kc] = int((valid & i & j & k).sum())
        assert sum(v for k,v in row.items() if k.startswith("SUT")) == valid.sum()
        yield row


def moving(x):
    y = np.full_like(x,np.nan)
    y[99:] = np.convolve(x,np.ones(100)/100,"valid")
    return y


def band(x):
    return np.where(x<200,0,np.where(x<=210,1,2))


def support(label, all_q, strong):
    source = all_q["measured"]
    truth = moving(source["FPT"])
    y = source["SUT"]
    for m,q in all_q.items():
        value = moving(q["FPT"])
        keep = strong["SUT"] & np.isfinite(truth+value)
        opposed = keep & (abs(q["SUT"])>5) & (q["SUT"]*y<0)
        rank = band(truth)-band(value)
        for name, group in (("all",keep), ("opposed",opposed)):
            row = dict(start=label,method=m,group=name,n=int(group.sum()),
                       measured=mean(truth[group]), modeled=mean(value[group]),
                       bias=mean((value-truth)[group]),rmse=rms((value-truth)[group]),
                       deficit=int((group & (value<truth)).sum()),
                       lowBand=int((group & (rank>0)).sum()),sameBand=int((group & (rank==0)).sum()),
                       highBand=int((group & (rank<0)).sum()))
            for i in range(3):
                for j in range(3):
                    row[f"obs{i}_model{j}"] = int((group & (band(truth)==i) & (band(value)==j)).sum())
            for station in ("SUT", "SSS", "SDC"):
                actual = moving(source[station])
                predicted = moving(q[station])
                valid = group & np.isfinite(actual+predicted)
                row[station+"N"] = int(valid.sum())
                row[station+"Mean"] = mean(actual[valid])
                row[station+"Bias"] = mean((predicted-actual)[valid])
                row[station+"RMS"] = rms((predicted-actual)[valid])
            yield row


def validate(folder):
    entries = {}
    for name,url in sources():
        page = folder / name
        row = dict(url=url, sha256=sha(page))
        if name.endswith(".html"):
            site = name[:3]
            text = " ".join(re.sub(r"<[^>]+>"," ",page.read_text()).split())
            assert "Station ID "+site in text and IDENTITY[site] in text
            row["name"] = IDENTITY[site]
            row["coordinates"] = [float(re.search(k+" (-?[.0-9]+)",text).group(1)) for k in ("Latitude","Longitude")]
        entries[name] = row
    if (HERE/"pages.json").exists():
        previous = json.loads((HERE/"pages.json").read_bytes())
        assert {k:v["sha256"] for k,v in entries.items()} == {k:v["sha256"] for k,v in previous.items()}
    return entries


def main(folder, base, meter, out):
    entries = validate(folder)
    controls, directions, supply, balance = [], [], [], []
    for label in DATES:
        t, series, original, strong = inputs(base, meter, label)
        confirm(label, series, original, strong)
        observed, info = observe(folder, label, t)
        entries[label+".json"]["coverage"] = info
        controls.extend(control(label,series,original,observed))
        measured = dict(original)
        for s in STATIONS:
            measured[s] = np.column_stack([observed[s,k] for k in (20,1)])
        data = discharge(series,measured)
        directions.extend(reversal(label,data,strong))
        supply.extend(support(label,data,strong))
        balance.extend(budget(label,series,measured))
    out.mkdir(mode=0o700)
    for name, rows in (("readings",controls),("directions",directions),("supply",supply),("budget",balance)):
        write(out/(name+".csv"),rows)
    (out/"pages.json").write_text(json.dumps(entries,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
