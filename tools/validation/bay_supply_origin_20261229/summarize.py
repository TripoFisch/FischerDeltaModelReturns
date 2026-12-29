"""Check all source budgets and masks independently. Rebuild summaries from the public ledgers."""
from pathlib import Path
from hashlib import sha256
from statistics import mean,median
import json
import os
import sys


HERE = Path(__file__).resolve().parent
OLD = Path(os.environ.get("VAL", HERE.parent)) / "bay_montezuma_20261229"
REG = OLD / "discovery-transfer-regional.json"
QUAL = OLD / "discovery-transfer-competitor.json"
CASES = "nov02 oct03 nov19 sep03 oct18 aug19".split()
SOURCES = "drains sac vernalis".split()
TARGET = "OBI MDM SRH".split()


def read(p):
    return json.loads(p.read_bytes())


def receipt(p):
    return sha256(p.read_bytes()).hexdigest()


def store(name, value):
    (HERE/(name+".json")).write_text(json.dumps(value,separators=(",",":"),allow_nan=False)+"\n")


def budget(d):
    v=d["budget"]
    x=v["mass_end"]-v["mass_start"]-v["in"]+v["out"]
    assert abs(x-v["unaccounted"])<=max(1.,v["in"],v["mass_start"])*1e-8
    assert abs(x)/max(1.,v["in"],v["mass_start"])<1e-6
    assert d["minimum"]>=0
    return abs(x)/max(1.,v["in"],v["mass_start"])


def aggregate(rows):
    if not rows:
        return dict(periods=0)
    initial=[x["prior"] for x in rows]
    trial=[x["after"] for x in rows]
    reference=[x for x in rows if x["hold"] is not None]
    return dict(periods=len(rows),prior=mean(initial),after=mean(trial),
                prior_median=median(initial),after_median=median(trial),
                reduced=sum(q<p for p,q in zip(initial,trial)),worse5=sum(q>p*1.05 for p,q in zip(initial,trial)),
                reference_n=len(reference),reference=mean(x["hold"] for x in reference) if reference else None,
                wins_before=sum(x["prior"]<x["hold"] for x in reference),
                wins_after=sum(x["after"]<x["hold"] for x in reference))


def loads():
    assert receipt(REG)=="4e868f49b9aba720bb68f9501915577716fc587fa8e2c9fb1c18d713102a69d5"
    assert receipt(QUAL)=="60f58418d922d88255946380260a912abd781cf3dac180fbde23f211ee57b6f0"
    reg=read(REG)
    comp=read(QUAL)["pairs"]
    refs={p.name:receipt(p) for p in (REG,QUAL)}
    all_drivers={}
    saved=read(HERE/"loading-records.json") if "--public" in sys.argv else {}
    for c in CASES:
        runs={}
        for n in ["control"]+SOURCES:
            key=c+"-load-"+n
            p=HERE/(key+".json")
            if "--public" in sys.argv:
                if n in saved.get(c,{}):runs[n]=saved[c][n]
            elif p.is_file():runs[n]=read(p)
        if runs:
            assert runs["control"]["run"]==runs["control"]["base"]
            all_drivers[c]=runs
    store("loading-records",all_drivers)
    results={}
    for n in SOURCES:
        rows=[]; matched=[]; support=[]; qmiss=[]; errors=[]
        for c,runs in all_drivers.items():
            if n not in runs:continue
            a=runs[n]
            ctrl=runs["control"]
            assert a["case"]==c and a["arm"]==n
            assert all(a[k]==ctrl[k] for k in ("base","times","observed","water"))
            errors.extend(budget(b) for b in (a,ctrl))
            for band,point in a["bands"].items():
                original=reg[c][band]
                assert len(point)==len(original)==43
                for (s,x),(label,check) in zip(point.items(),original.items(),strict=True):
                    assert x["n"]==check["n"]
                    if x["n"]<24: continue
                    assert abs(x["prior"]-check["prior"]["rmse"])<1e-7
                    assert abs(x["bias"]-check["prior"]["bias"])<1e-7
                    assert abs(ctrl["bands"][band][s]["after"]-x["prior"])<1e-7
                    row=dict(x,site=s,case=c,band=band,held=check["withheld"])
                    rows.append(row)
                    q=comp.get(c,{}).get(band,{}).get(label)
                    if not q or not q["aligned"]:continue
                    if q["n"]!=x["n"] or abs(q["prior"]["rmse"]-x["prior"])>1e-7:
                        qmiss.append([c,s,band]);continue
                    matched.append(dict(row,hold=q["qual"]["rmse"]))
            # QUAL uses the same observations, restricting each mask further to
            # finite comparator readings. Equal counts certify unchanged support.
            for label,q in comp.get(c,{}).get("five",{}).items():
                if not q["aligned"]:continue
                keys=list(reg[c]["whole"])
                s=list(a["bands"]["whole"])[keys.index(label)]
                parts=[a["bands"][b][s] for b in ("d1-2","d3-5")]
                count=sum(x["n"] for x in parts)
                if count!=q["n"] or any(x["n"]<24 for x in parts):
                    qmiss.append([c,s,"five"]);continue
                def rms(k):
                    return (sum(x[k]**2*x["n"] for x in parts)/count)**.5
                assert abs(rms("prior")-q["prior"]["rmse"])<1e-7
                matched.append(dict(case=c,site=s,band="five",n=count,
                                    prior=rms("prior"),after=rms("after"),hold=q["qual"]["rmse"]))
            support.append(c)
        by_band={}
        for band in reg["nov02"]:
            subset=[v for v in rows if v["band"]==band]
            by_band[band]=dict(all=aggregate(subset),held=aggregate([v for v in subset if v["held"]]),
                               other=aggregate([v for v in subset if v["site"] not in TARGET]),
                               **{s:aggregate([v for v in subset if v["site"]==s]) for s in TARGET})
        q={b:aggregate([v for v in matched if v["band"]==b]) for b in ("whole","five","week2")}
        worst=[dict(case=v["case"],site=v["site"],band=v["band"],prior=v["prior"],after=v["after"])
               for v in rows if v["after"]>1.05*v["prior"]]
        targets={s:[v for v in rows if v["band"]=="whole" and v["site"]==s] for s in TARGET}
        changes={s:dict(bias=mean(v["bias"] for v in block),shift=mean(v["shift"] for v in block))
                 for s,block in targets.items() if block}
        results[n]=dict(cases=support,largest_mass=max(errors),bands=by_band,aligned=q,
                      unsupported_aligned=qmiss,losses=worst,targets=targets,changes=changes,
                      aligned_rows=matched)
        print(n,len(support),by_band["whole"]["all"],"veto",len(worst),"qual",q["whole"],flush=True)
    store("loading-summary",dict(reference=refs,methods=results))


def tags():
    traces={}; full={}; memory={}; errors=[]; limits=[]; residuals=[]
    saved=read(HERE/"water-records.json") if "--public" in sys.argv else {}
    pre_saved=read(HERE/"memory-records.json") if "--public" in sys.argv else {}
    for c in CASES:
        archive={}
        for k in SOURCES+["incoming","ocean","remainder","past-drains","past-rivers"]:
            path=HERE/(c+"-"+k+".json")
            if "--public" in sys.argv:
                if k not in saved.get(c,{}) and k not in pre_saved.get(c,{}):continue
                d=archive[k]=(pre_saved if k.startswith("past-") else saved)[c][k]
            else:
                if not path.exists():continue
                d=archive[k]=read(path)
            assert d["case"]==c and d["tag"]==k.removeprefix("past-")
            residuals.append(budget(d))
            limits.append(d["maximum"])
        if not archive:continue
        control=archive["incoming"]
        for k,d in archive.items():
            assert all(d[x]==control[x] for x in ("times","columns","issue","end"))
            assert len(d["columns"])==43
            if k.startswith("past-"):
                assert d["issue"]-d["start"]==604800
            for band in d["scores"]:
                n=d["scores"][band]["readings"]
                assert n==control["scores"][band]["readings"]
                if band=="whole":assert n==(1328 if c=="nov19" else 1344)
        traces[c]={k:d for k,d in archive.items() if not k.startswith("past-")}
        pre={k:d for k,d in archive.items() if k.startswith("past-")}
        if pre:memory[c]=pre
        for s in TARGET:
            j=control["columns"].index(s)
            block=full.setdefault(s,{})[c]={}
            for band in control["scores"]:
                row=block[band]={k:d["scores"][band]["mean"][j] for k,d in archive.items()}
                if "remainder" in row and "ocean" in row:
                    gap=row["incoming"]-sum(row[k] for k in SOURCES+["ocean","remainder"])
                    row["unclosed_tags"]=gap
                    errors.append(abs(gap))
    summary={}
    for s,series in full.items():
        sections={}
        for band in ("whole","day1","early","late","day14"):
            block=[v[band] for v in series.values()]
            sections[band]={k:dict(n=len(available),mean=mean(available),minimum=min(available),
                                     maximum=max(available)) for k in sorted(set().union(*block))
                            if (available:=[r[k] for r in block if k in r])}
        summary[s]=sections
        print(s,{k:(x["n"],round(x["mean"],6)) for k,x in sections["whole"].items()})
    source=dict(tracer_mass=max(residuals),peak=max(limits),maximum_target_separate_arm_gap=max(errors,default=None))
    print(source)
    store("water-records",traces)
    store("memory-records",memory)
    store("water-summary",dict(checks=source,summary=summary,details=full))


if __name__=="__main__":
    for action in sys.argv[1:]:
        if action!="--public": {"loading":loads,"water":tags}[action]()
