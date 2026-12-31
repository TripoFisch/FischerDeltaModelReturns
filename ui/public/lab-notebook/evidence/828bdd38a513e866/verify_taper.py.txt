"""Recheck sources, non-intervention periods and pooled comparisons."""
from unittest.mock import patch

import verify_risk
from grade_taper import HERE,INPUT,ROUTES,DAYS,MATCH,WINDOW,digest,read,grouped,invariant,decisions
from source_taper import synthetic
from grade_taper import rows,within
from verify_projection import match


def main():
    synthetic()
    record = read(HERE/"receipt.json")
    assert record["original"]==digest(ROUTES/"receipt.json")
    assert record["inputs"]==digest(INPUT/"receipt.json")
    old = read(ROUTES/"receipt.json")["records"]
    good = True
    for d in DAYS:
        for k,(wait,ramp) in WINDOW.items():
            assert wait in (168,240) and ramp in (12,24)
            test = record["records"][d][k]
            good &= test["valid"] and test["completed"]
            if test["completed"]:
                assert test["same_steps"]>=wait*12
                for part in (*MATCH,"unchanged"):
                    assert test[part]==old[d]["original"][part]
            if test["valid"]:
                assert test["bank_flux"]==0. and all(test["budgets"].values())
                assert test["supply_balanced"]
                assert test["upstream"]["node703"]["absolute_m3"]<=.001
                assert all(r["passed"] for label,r in test["upstream"].items() if label!="node703")
    assert good==record["eligible"]
    if good:
        with patch.object(verify_risk,"HERE",HERE):
            scores = list(verify_risk.typed())
        offsets = list(rows(HERE/"offsets.csv"))
        for r in offsets:
            for k in ("global_offset","local_offset","fixed_rms","within_rms","identity_error"):
                r[k] = float(r[k])
            assert r["identity_error"]<1.e-10
            assert abs(r["fixed_rms"]**2-r["within_rms"]**2-(r["global_offset"]-r["local_offset"])**2)<1.e-10
        checks = invariant(scores,offsets)
        pooled = list(grouped(scores))
        match(pooled,HERE/"pooled.csv")
        additional = list(grouped(within(scores,offsets)))
        match(additional,HERE/"within.csv")
        assert read(HERE/"decision.json")==dict(history=checks,original=decisions(pooled,False),
                                                diagnostic=decisions(additional,True),promote=False)
    print("Source ramps, historical control identity, budget and pooled decisions verified.")


if __name__=="__main__":
    main()
