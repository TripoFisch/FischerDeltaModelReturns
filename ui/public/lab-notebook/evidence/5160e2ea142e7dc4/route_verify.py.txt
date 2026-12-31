"""Check the full network responses to changing a single reconstructed source."""
from unittest.mock import patch

import verify_risk
from route_grade import (DAYS,HERE,INPUT,MODES,RISK,decision,digest,grouped,read,rows)
from route_replay import synthetic
from verify_projection import match


def check():
    synthetic()
    report = read(HERE/"receipt.json")
    assert report["risk"]==digest(RISK/"receipt.json")
    assert report["forcing"]==digest(INPUT/"receipt.json")
    eligible = True
    for d in DAYS:
        group = report["records"][d]
        assert group["original"]["valid"]
        for name in MODES:
            r = group[name]
            assert r["day"]==d and r["member"]==name
            eligible &= r["completed"] and r["valid"]
            if r["completed"]:
                assert group["original"]["unchanged"]==r["unchanged"]
                assert r["preissue"]==group["original"]["preissue"]
                assert r["preissue_gate"]==group["original"]["preissue_gate"]
            if r["valid"]:
                assert all(r["budgets"].values()) and r["bank_flux"]==0.
                assert all(v["passed"] for k,v in r["upstream"].items() if k!="node703")
                assert r["upstream"]["node703"]["absolute_m3"]<=.001
    assert eligible==report["eligible"]
    if eligible:
        with patch.object(verify_risk,"HERE",HERE):
            pooled = list(grouped(verify_risk.typed()))
        match(pooled,HERE/"pooled.csv")
        assert read(HERE/"decision.json")==decision(pooled)
        direct = {(r["start"],r["period"],r["method"]):r for r in rows(HERE/"starts.csv")
                  if r["station"]=="FPT" and r["field"]=="discharge"}
        for r in rows(HERE/"response.csv"):
            key = r["day"],"all" if r["week"]=="whole" else r["week"]
            for method,col in (("base","original"),(r["source"],"routed")):
                row = direct[*key,method]
                assert int(row["n"])==int(r["n"])
                assert abs(float(row["rmse"])-float(r[col]))<1.e-8
    print("Reconstructed source controls, closure, timing and held-out publication limits checked.")


if __name__=="__main__":
    check()
