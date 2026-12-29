"""Roll up completed pressure checks. Incomplete pilots never contribute to six-date summaries."""
import json
import numpy as np
from marsh import CASES, HERE, save


def primary(data,arm):
    result={}
    for a in ("base",arm):
        rows=[v[a] for v in data]
        timing=np.array([x["delay_metric"] for x in rows])
        flow=np.array([x["nsl_flow"]["rmse"] for x in rows])
        r=result[a]=dict(phase=timing.mean(),flow=flow.mean(),worst_salt_ppm=max(x["remainder"] for x in rows)*1e6,
                         worst_continuity_ppm=max(x["continuity"] for x in rows)*1e6,detail={})
        for k in ("river_side","marsh_side","NSL"):
            r["detail"][k]={field:np.mean([abs(x[k][field]) for x in rows]) for field in
                             ("phase_error_min","raw_level_rmse_ft","demeaned_rmse_ft","head_rmse_ft","head_demeaned_rmse_ft")}
        if a=="base":
            pt,fl=timing,flow
        else:
            r["both_wins"]=((timing<pt)&(flow<fl)).sum()
            if rows[0]["record"]["storage"]:
                ponds=[x["record"]["island"] for x in rows]
                r.update(ever_wet=[i["ever_wet"] for i in ponds],max_residual_ppm=1.e6*max(i["gross_fraction"] for i in ponds),
                         ranges_m3=[[i["min_m3"],i["max_m3"]] for i in ponds])
    return result


def main():
    d=json.loads((HERE/"pressure-final-detail.json").read_bytes())
    p=json.loads((HERE/"pressure-final-summary.json").read_bytes())
    result={}
    for a,r in p.items():
        if r["pass_screen"]:
            assert all(a in d[c] for c in CASES)
            criteria=json.loads((HERE/(a+"-admission.json")).read_bytes())
            assert criteria==r
            result[a]=primary([d[c] for c in CASES],a)
            print(a,result[a][a]["phase"],result[a][a]["flow"],result[a][a]["both_wins"])
    save("six-pressure.json",result)


if __name__=="__main__":
    main()
