"""Aggregate the direct, face and group comparisons. Keep failed runs visible."""
import json

from sill_block import METHODS,VARIANTS,WORK,HERE,sha,save,tasks


def read_trials(root,items,program):
    rows=[]
    for c,m,variant,ts,end in items:
        path=root/(c+"-"+m+"-"+variant+"-"+str(ts)+".json")
        r=json.loads(path.read_bytes())
        assert (r["case"],r["method"],r["mode"],r["ts"],r["stop"])==(c,m,variant,ts,end)
        assert r["data"]==sha(WORK/(c+".dat")) and r["program"]==program
        if r["returncode"]==0:
            assert str(end) in r["windows"]
        rows.append(r)
    return rows


def summary(rows):
    out={}
    for r in rows:
        c,m,mode,t,end=(r[k] for k in ("case","method","mode","ts","stop"))
        b=r["windows"].get(str(end))
        group=out.setdefault(c+"/"+str(t),{k:{} for k in METHODS})
        if b is None:
            group[m][mode]=dict(missing=True,error=r.get("error"))
            continue
        if c=="rest":
            group[m][mode]=dict(drift=b["drift"],maximum_speed=b["peak"],closure=b["closure"])
            continue
        x={k:b.get(k) for k in ("share","swing","range","accepted","reverse","imbalance","minimum","steps")}
        if c=="full" and x["share"] is not None:
            x["width_error"]=x["share"]-10/26
        group[m][mode]=x
    for name,cases in out.items():
        if name.startswith("rest"):continue
        for m in METHODS:
            arms=cases[m]
            s=lambda k:arms[k].get("share")
            for a,x in arms.items():
                if s(a) is not None and s("direct") is not None:
                    x["from_direct"]=s(a)-s("direct")
                    x["key_change"]=abs(x["from_direct"])>.01 or not x["accepted"]
            if s("direct") is not None and s("direct-face") is not None:
                cases[m+"_regroup"]=(abs(s("direct")-s("direct-face"))<.0005)
        cases["paired"]={a:cases["semi"][a]["share"]-cases["explicit"][a]["share"] for a in VARIANTS
            if all(cases[k][a].get("share") is not None for k in METHODS)}
    return out


def main():
    receipt=json.loads((HERE/"sill-block-build.json").read_bytes())
    rows=read_trials(WORK,tasks(),receipt["binary"])
    assert len(rows)==74
    agg=summary(rows)
    save("sill-block-windows.json",rows)
    save("sill-block-summary.json",dict(
        version=sha(HERE/"sill-block-build.json"),windows=sha(HERE/"sill-block-windows.json"),
        timing="keys give case and reciprocal network step in seconds; all reported shares are fractions",
        summary=agg))
    print("Runs",len(rows),"errors",sum(r["returncode"]!=0 for r in rows))
    for name,r in agg.items():
        print(name)
        if name.startswith("rest"):
            print(r)
            continue
        for k in METHODS:
            x=r[k]
            print(k,r.get(k+"_regroup"),*[("?" if a.get("share") is None else
             "{:.4f}{}".format(100*a["share"],"" if a["accepted"] else "!")) for a in x.values()])


if __name__=="__main__":main()
