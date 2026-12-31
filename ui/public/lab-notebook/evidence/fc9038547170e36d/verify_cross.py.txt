"""Rebuild the signed schedule screen and source timing table from aggregate files."""
from pathlib import Path
import numpy as np
from grade_cross import (announcements,gate,criterion,BUDGET,DAYS,NAMES,HASH,
                         SHIFTS,SETTINGS,WEEKS,read,digest,rows,CASES)
from verify_projection import match

HERE = Path(__file__).resolve().parent


def examples():
    head = np.r_[np.full(3,6.),0.,np.full(4,-5.01),np.zeros(24),np.ones(6)]
    state = np.array(["closed"]*8+["open"]*30)
    flag,runs = gate(state,head)
    np.testing.assert_array_equal(np.flatnonzero(flag),np.arange(4,32))
    assert runs==dict(passages=1,longest_passage=4,quiet=1,longest_quiet=24)
    state[4] = "transition"
    state[12] = "transition"
    assert not gate(state,head)[0].any()


def verify():
    examples()
    receipt = read(HERE/"receipt.json")
    assert tuple(receipt["source"])==HASH
    assert receipt["link"]==digest(BUDGET/"receipt.json")
    budget = read(BUDGET/"receipt.json")["records"]
    stamps = rows(HERE/"head.csv")
    assert len(stamps)==len(DAYS)*len(NAMES)*len(SHIFTS)*len(WEEKS)*len(SETTINGS)
    for day in DAYS:
        for m in NAMES:
            rule = receipt["records"][day][m]
            assert rule["water"]==CASES[day]["water_sha256"]
            assert rule["archive"]==budget[day][m]["digest"]
            for shift in SHIFTS:
                case = [r for r in stamps if r["day"]==day and r["method"]==m and int(r["shift"])==shift]
                combined = [r for r in case if r["week"]=="both"]
                assert sum(int(r["n"]) for r in combined)==budget[day][m]["steps"]
                if m!="dsm":
                    assert sum(int(r["solver_input_difference"]) for r in combined)==rule["different"]
                for label in SETTINGS:
                    selected = [r for r in case if r["state"]==label]
                    large = next(r for r in selected if r["week"]=="both")
                    for k in ("n","mismatch","through","small","head_zero","input_zero","moving_inside"):
                        assert int(large[k])==sum(int(r[k]) for r in selected if r["week"]!="both")
                    assert int(large["moving_inside"])<=int(large["head_zero"])
                    assert int(large["n"])==sum(int(large[k]) for k in ("through","small","head_zero"))
    controls = announcements()
    assert not any(r["verified_receipt"] for r in controls)
    match([{k:str(v) if isinstance(v,bool) else v for k,v in r.items()} for r in controls],HERE/"notices.csv")
    stats = rows(HERE/"stations.csv")
    for r in stats:
        r["shift"],r["n"] = int(r["shift"]),int(r["n"])
        assert int(r["opposed"])<=int(r["strong"])<=r["n"]
        r["rmse"] = float(r["rmse"]) if r["n"] else None
        for k in ("closed","support"):
            assert r[k] in ("True","False")
            r[k] = r[k]=="True"
        if r["n"]:
            assert abs(float(r["bias"]))<=r["rmse"]+1.e-8
            assert abs(float(r["bias"])-float(r["model"])+float(r["measured"]))<1.e-8
    assert criterion(stats)==read(HERE/"decision.json")
    print("Timing, source digests, state partitions, support thresholds and decision reproduced.")


if __name__=="__main__":
    verify()
