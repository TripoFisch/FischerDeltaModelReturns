"""Use the plan-area check in a separate pass. Preserve the original ambiguity counts."""
from collections import Counter
import json
from marsh import HERE,save,sha
from vegetation_source import appendix,compare,geometry

PRIOR=HERE/"vegetation-source.json"


def review():
    data=json.loads(PRIOR.read_bytes())
    ref=appendix()
    rows=[]
    for item in data["cases"]:
        fits=geometry(item)
        assert len(fits)==item["candidates"]
        # Test the hypothesis that workbook x is stem plan fraction.
        # Match its own reported decimal places rather than picking
        # whichever of the two solutions fits the velocity.
        filtered=[g for g in fits if round(g["phi"],5)==round(item["area_check"],5)]
        r=dict(row=item["row"],from_sd=len(fits),from_both=len(filtered))
        if len(filtered)==1:
            geom=filtered[0]
            r.update(**geom)
            r.update(compare(dict(**{k:item[k] for k in ("u","h","s")},**geom),ref))
            if "test" in item:assert item["test"]==r["test"]
        rows.append(r)
    hist=Counter((r["stems"],r["k"]) for r in rows if "k" in r)
    valid=[x for x in rows if x.get("test")]
    out=dict(initial=sha(PRIOR),ambiguous_before=sum(r["from_sd"]!=1 for r in rows),
             ambiguous_after=sum(r["from_both"]!=1 for r in rows),
             compared=len(valid),distinct=len(set(r["test"] for r in valid)),
             counts=[dict(stems=m,height=k,records=v) for (m,k),v in sorted(hist.items())],
             slope_checks=sum(r["concordance"] for r in valid))
    print(out)
    save("vegetation-coverage.json",dict(summary=out,cases=rows))


if __name__=="__main__":review()
