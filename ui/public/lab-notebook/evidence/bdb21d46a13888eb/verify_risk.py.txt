"""Replay the gate-risk acceptance checks from public summaries and private digests."""
from grade_risk import (BALANCE,BRIDGE,DAYS,HERE,KINDS,RUNS,digest,decision,events,grouped,read,rows)
from risk_flow import DELAYS,synthetic
from verify_projection import match


def typed():
    for row in rows(HERE/"starts.csv"):
        for k,v in row.items():
            if k in ("location","start","station","field","period","method"):
                continue
            if k=="supported":
                assert v in ("True","False")
                row[k] = v=="True"
            elif not v:
                row[k] = None
            elif k in ("n","strong","opposed"):
                row[k] = int(v)
            else:
                row[k] = float(v)
        yield row


def test():
    synthetic()
    match(list(events()),HERE/"events.csv")
    proof = read(HERE/"receipt.json")
    controls = read(BRIDGE/"receipt.json")["records"]
    assert proof["cross"]==digest(BRIDGE/"receipt.json")
    assert proof["water"]==digest(BALANCE/"receipt.json")
    eligible = True
    for d in DAYS:
        for kind in KINDS:
            family = proof["records"][d][kind]
            each = family["batch"]
            old = each["original"]
            assert old["historical"]==controls[d][kind]["digest"]
            assert old["valid"] and old["completed"]
            ready = True
            for name in RUNS:
                r = each[name]
                assert r["day"]==d and r["kind"]==kind and r["member"]==name
                if r["valid"]:
                    assert all(r["budgets"].values()) and r["bank_flux"]==0.
                    if kind=="coupled":
                        assert r["linked"]["balances"]
                if r["completed"]:
                    for k in ("preissue","preissue_gate","past_gate","other_series","controls","initial"):
                        assert r[k]==old[k]
                ready &= r["valid"] and r["completed"]
            eligible &= ready
            if ready:
                full = 3984 if d=="11-19" else 4032
                for k in DELAYS:
                    assert family["prefix"]["original_"+k]==each[k]["same_steps"]
                expected = {"hold_early":576,"hold_later":2016,"early_later":576}
                for k,n in expected.items():
                    assert family["prefix"][k]==(n if old["initial"] else full)
    assert eligible==proof["eligible"]
    if eligible:
        summary = list(grouped(typed()))
        match(summary,HERE/"pooled.csv")
        assert decision(summary)==read(HERE/"decision.json")
        for r in rows(HERE/"envelope.csv"):
            assert 0<=int(r["varying_inside"])<=int(r["changing"])<=int(r["n"])
            assert int(r["varying_inside"])<=int(r["inside"])<=int(r["n"])
            assert 0.<=float(r["width_rms"])<=float(r["maximum"])+1.e-8
    print("Past invariance, schedule tests, budgets, event counts and score decisions verified.")


if __name__=="__main__":
    test()
