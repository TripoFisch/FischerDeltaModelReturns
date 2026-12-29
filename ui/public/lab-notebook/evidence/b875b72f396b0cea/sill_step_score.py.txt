"""Collect every staged numerical control without ranking fit to the field."""
import json
from sill_step import ORIGINAL,OUTPUT,TESTS
from marsh import save

METHODS=("semi-implicit","explicit")


def records(key):
    out={}
    for scheme in METHODS:
        p=OUTPUT/(key+"-"+scheme+".json")
        if key=="shorter" and not p.exists():
            return None
        r=json.loads(p.read_bytes())
        assert r["scheme"]==scheme and r["case"]==key
        out[scheme]=r
    assert len({r["source"] for r in out.values()})==1
    return out


def read(rd,sec):
    return rd["windows"][str(sec)]


def within_support(r):
    return r["steady"] and r["valid"] and r["swing"]<.002 and r["closure"]<1e-6


def review():
    cases={k:records(k) for k in TESTS}
    if cases["shorter"] is None:
        trial=cases["short"]
        assert any(r["status"]!="completed" for r in trial.values()) or abs(
                read(trial["explicit"],960)["share"]-read(trial["semi-implicit"],960)["share"])>.005
        del cases["shorter"]
    rows={}
    for k,tests in cases.items():
        row=rows[k]={}
        for s,r in tests.items():
            if r["status"]!="completed":
                row[s]=dict(status=r["status"])
                continue
            a=read(r,480)
            b=read(r,960)
            row[s]=dict(share_points=b["share"]*100,change_since_480=(b["share"]-a["share"])*100,
                        valid=b["valid"],steady=b["steady"],usable=within_support(b),
                        crossing_over_inflow=sum(b["rate"][3:6])/b["rate"][0],
                        last_share_span=b["swing"]*100,outflow_mismatch=b["imbalance"],
                        max_velocity_range=b["max_velocity_spread"],peak_closure=b["closure"],
                        side_threshold_effect=100*(b["side09"]-b["share"]))
            if k=="A1":
                path=ORIGINAL/("A1-"+("reference" if s=="semi-implicit" else "explicit")+".json")
                old=json.loads(path.read_bytes())
                assert old["source"]==r["source"]
                row[s].update(first_run_seconds=old["time"],
                    repeat_difference=100*(read(r,old["time"])["share"]-old["share"]),
                    difference_at_480=100*(a["share"]-old["share"]))
            if k in ("full","reverse"):
                row[s]["uniform"]=all(abs(z["share"]-1/2.6)<.0005 and z["max_velocity_spread"]<1.e-4
                                       for z in (a,b))
        if all("share_points" in row[s] for s in METHODS):
            gain=row["semi-implicit"]["share_points"]-row["explicit"]["share_points"]
            row.update(difference_points=gain,exceeds_one=abs(gain)>1.,
                       both_settled=all(row[s]["usable"] for s in METHODS))
        print(k,row.get("difference_points"),row.get("both_settled"),flush=True)
    for m,k in (("full","reverse"),("A1","mirror")):
        for s in METHODS:
            x,y=rows[m][s],rows[k][s]
            if "share_points" in x and "share_points" in y:
                y["mirror_difference"]=y["share_points"]-x["share_points"]
    scale=dict(dt_s="step",rates_m3s=["inlet","main","side","before_inlet","along_sill",
             "along_dam","outflow_below_y09"],
             incoming="positive inlet, all other signs toward side or out of the model",
             rate_window="previous 20 one-second transfers, averaged over the window",
             panels_m=["mean_head","range","side_minus_main"],section_x_m=list(next(iter(cases["A1"].values()))["sections"]),
             speed_ms=["mean","range","minimum","maximum"],
             share="fraction of signed downstream outflow on the side below y = 1 m",
             side09="same cut below y = 0.9 m",precision="unrounded SI except seconds")
    save("sill-step-checks.json",dict(scale=scale,checks=rows))
    save("sill-step-windows.json",cases)


if __name__=="__main__":
    review()
