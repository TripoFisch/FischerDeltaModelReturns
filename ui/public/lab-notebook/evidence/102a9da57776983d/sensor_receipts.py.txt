"""Verify that requested gate sensors fired and report changes against the held state."""
import json

from followup import ACTIVE, ARMS
from marsh import HERE, save, sha


def main():
    outcomes=json.loads((HERE/"sensor-change.json").read_bytes())
    evidence={}
    for a in ARMS:
        both=[]
        details={}
        for c in ACTIVE:
            source=HERE/(c+"-"+a+"-calls.json")
            hits=json.loads(source.read_bytes())
            assert (hits["head"]>0)==(a in ("head","both"))
            assert (hits["velocity"]>0)==(a in ("speed","both"))
            pair=outcomes[a][c]
            reference,=[k for k in pair if k!=a]
            x,y=pair[reference],pair[a]
            improved=y["flow"]["rmse"] < x["flow"]["rmse"]-1e-8 and abs(y["flow"]["bias"]) < abs(x["flow"]["bias"])-1e-8
            both.append(improved)
            details[c]=dict(sha256=sha(source),calls=hits,changed=y["altered_steps"],
                            open_difference=y["open_steps"]-x["open_steps"],
                            gate_reversals=y["reversals"]-x["reversals"],
                            nsl_reversals=y["nsl_reversals"]-x["nsl_reversals"],
                            improved_both=improved)
        evidence[a]=dict(details=details,improved_both=sum(both),starts=len(ACTIVE),
                         altered_steps=sum(r["changed"] for r in details.values()))
        print(a,sum(both),[row["changed"] for row in details.values()])
    save("sensor-activity.json",evidence)


if __name__=="__main__":
    main()
