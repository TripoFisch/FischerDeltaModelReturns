"""Check spatial tags without the native simulation histories."""
import math

GROUPS=("local","upstream","remote")
PAIRS=("DGL_GLE","ORX_DGL","GLE_GLC")


def compare(dists,sources,readings):
    assert set(dists)==set(sources)==set(readings)
    all_rows={pair:[] for pair in PAIRS}
    details={}
    for c,d in dists.items():
        arms=d["arms"]
        ctrl=readings[c]["control"]
        inherited=sources[c]["initial"]
        supplied=sources[c]["supplied"]
        warm=arms["warm_zero"]
        assert sum(a["channel_cells"] for a in arms.values())==d["cells"]
        assert warm["budget"]["mass_start"]==0.
        assert warm["budget"]["in"]>0.
        assert set(arms)==set(GROUPS+("warm_zero",))
        for a,x in arms.items():
            b=x["budget"]
            assert x["case"]==c and x["minimum"]>=0.
            assert a=="warm_zero" or b["in"]==0.
            error=b["mass_end"]-b["mass_start"]-b["in"]+b["out"]
            scale=max(1.,b["mass_start"],b["in"])
            assert abs(error-b["unaccounted"])<1.e-8*scale
            assert x["passed"]==(abs(b["unaccounted"])/scale<1.e-6)
        masses={k:arms[k]["budget"]["mass_start"]/ctrl["budget"]["mass_start"] for k in GROUPS}
        assert math.isclose(sum(masses.values()),1.,rel_tol=1.e-12)
        failed=[k for k,v in arms.items() if not v["passed"]]
        data=details[c]=dict(masses=masses,failed=failed,
                 frozen_substeps=d["prior_steps"],new_substeps=supplied["budget"]["substeps_most"],
                 base_substeps=ctrl["budget"]["substeps_most"],identical=warm["run"]==supplied["run"],
                 max_residual=max(z["residual"] for z in arms.values()),pairs={})
        if failed:
            continue
        for pair in PAIRS:
            rows=[]
            series={k:z["blocks"][pair] for k,z in arms.items()}
            series.update(initial=inherited["blocks"][pair],supplied=supplied["blocks"][pair])
            for j,ref in enumerate(ctrl["blocks"][pair]):
                row=dict(n=ref["n"],block=ref["block"])
                for k,v in series.items():
                    assert len(v)==len(ctrl["blocks"][pair])
                    assert all(ref[q]==v[j][q] for q in ("block","n","observed"))
                    row[k]=v[j]["mean"]
                row["gap"]=sum(row[k] for k in GROUPS)-row["initial"]
                row["warm_change"]=row["warm_zero"]-row["supplied"]
                rows.append(row)
            data["pairs"][pair]=group(rows)
            for j,item in enumerate(rows):
                all_rows[pair].append(dict(item,early=j<2,late=j>=len(rows)-2))
    return dict(cases=details,pooled={k:group(v,True) for k,v in all_rows.items()})


def group(rows,pooled=False):
    first=[v for v in rows if v["early"]] if pooled else rows[:2]
    last=[v for v in rows if v["late"]] if pooled else rows[-2:]
    return dict(all=stats(rows),first=stats(first),last=stats(last),
                week2=stats([v for v in rows if v["block"]*25>=168]))


def stats(rows):
    total=sum(v["n"] for v in rows)
    if not rows:
        return dict(n=0,blocks=0)
    def weighted(k):
        return sum(v["n"]*v[k] for v in rows)/total
    means={k:weighted(k) for k in GROUPS+("gap","initial","supplied")}
    return dict(n=total,blocks=len(rows),means=means,
                max_gap=max(abs(v["gap"]) for v in rows),
                max_warm_change=max(abs(v["warm_change"]) for v in rows))
