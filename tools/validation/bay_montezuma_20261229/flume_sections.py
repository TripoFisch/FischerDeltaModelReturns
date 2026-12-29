"""Prepare section means and summaries from transcribed Qu (2005) laboratory facts.

Read external working transcription only. Reproduce the exact selection from
flume-evidence.md. No source PDF or copied article tables are redistributed.
"""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

from marsh import save

SOURCE="https://spectrum.library.concordia.ca/id/eprint/8653/1/NR09965.pdf"
B=.610
BASE={"low":(.047,.007,.149,"9.2"),"med":(.046,.014,.308,"9.4"),
      "high":(.046,.019,.409,"9.6")}
SELECT={"low":{"main":["0.213","-1.311","-2.131","-3.000"],"branch":["-0.287","-0.730","-1.230","-1.967","-2.557","-2.951"]},"med":{"main":["0.221","-1.287","-2.107","-3.000"],"branch":["-0.287","-0.730","-1.221","-2.000","-2.533","-3.000"]},"high":{"main":["0.221","-1.287","-2.107","-3.000"],"branch":["-0.287","-0.730","-1.221","-2.000","-2.533","-3.000"]}}


def build(filename):
    rows=json.loads(Path(filename).read_bytes())
    assert set(rows)==set(BASE)
    out={}
    def digest(r):
        return hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    for k,(q,b,r,num) in BASE.items():
        locations=["x"+x for x in SELECT[k]["main"]]+["y"+y for y in SELECT[k]["branch"]]
        assert sorted(rows[k])==sorted(locations)
        p=out[k]=dict(table=num,total_m3s=q,branch_m3s=b,fraction=r,
                      selected_sha256=digest(rows[k]),sections=[])
        for name in locations:
            axis=float(name[1:])
            across,z=np.array(rows[k][name],float).T
            assert len(across)==10 and np.all(np.diff(across)>0)
            assert across[0]<.025 and across[-1]>.975
            assert np.all((z>.1)&(z<.5))
            h=B*z
            mean=np.trapezoid(np.r_[h[0],h,h[-1]],np.r_[0,across,1])
            p["sections"].append(dict(at=name[0],coord=axis,n=len(h),
                 mean_m=mean,median_m=float(np.median(h)),arithmetic_m=float(np.mean(h)),
                 span_m=np.ptp(h),sd_m=np.std(h,ddof=1)))
        assert abs(q*r-b)<=.0005
        print(k,"section mm",np.round(np.array([s["mean_m"] for s in p["sections"]])*1e3,2))
    metadata=dict(downloaded_via_direct_http=False,mode="publicly indexed PDF table text, manual coordinate selection",
         source=SOURCE,accessed_utc="2026-12-29",selected_sha256=digest(rows),width_m=B,
         wall_height_m=.305,main_length_m=6.198,side_length_m=2.794,
         approach_length_m=2.794,angle_deg=90,bed_slope=0,material="Plexiglas",
         discharge_error_percent=3.,depth_resolution_mm=.1,dimensionless_depth_rounding=.001,
         cases=out)
    save("flume-sections.json",metadata)


if __name__=="__main__":
    build(sys.argv[1])
