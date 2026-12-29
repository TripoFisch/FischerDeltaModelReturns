"""Hold the archived operation fixed, combine two pre-existing geometric changes."""
import json
import sys
from unittest.mock import patch

import numpy as np

import additional_checks
from combination_scores import summaries,checks
from marsh import MC,HERE,CASES,save,sha
from pressure_results import PILOT,digest
from score45 import audit
import water45

PROFILES={"barct":"bank45","deepct":"deep45","reedct":"reed45"}
LABEL="bend45"
PARAMS=HERE/"pressure-coefficients.json"


def trial(c,arm):
    assert arm in PROFILES and c in CASES
    assert not (HERE/(c+"-"+arm+"-trace.json")).exists()
    if c not in PILOT:
        admitted=json.loads((HERE/(LABEL+"-admission.json")).read_bytes())
        assert admitted[arm]["pass_screen"]
    old=water45.gate_cases.unchanged
    block=water45.island
    measured=json.loads(PARAMS.read_bytes())
    assert len(measured)==7
    changed={}

    def apply(net,h,method):
        reference=old(net,h,method)
        for key,r in measured.items():
            i=net.channel_ids.index(int(key))
            a,b,L,n,sec=net.channels[i]
            assert abs(L-r["length"])<1.e-4 and abs(n-r["original"])<1.e-6
            net.channels[i]=(a,b,L,r["bend"],sec)
            changed[key]=[float(n),r["bend"]]
        return reference

    def receipt(path,data):
        assert len(changed)==7 and path==c+"-"+arm+"-trace.json"
        assert all(n<v for n,v in changed.values())
        data.update(calculation="bend + five entrances",profile=PROFILES[arm],
                  changes=changed,parameters=sha(PARAMS))
        if arm=="reedct":data["cover"]=sha(HERE/"reeds45.json")
        save(path,data)

    def restore(k):
        assert k==arm
        return block(PROFILES[arm])

    extended=dict(water45.PROFILES)
    extended.update({k:extended[v] for k,v in PROFILES.items()})
    with (patch.object(water45,"PROFILES",extended),patch.object(water45,"island",restore),
          patch.object(water45.gate_cases,"unchanged",apply),patch.object(water45,"save",receipt)):
        water45.trial(c,arm)


def previous(name):
    return json.loads((HERE/(name+".json")).read_bytes())


def review(full):
    selected=list(PROFILES)
    if full:
        admission=previous(LABEL+"-admission")
        selected=[k for k in selected if admission[k]["pass_screen"]]
        assert selected
    data={}
    west={}
    for c in (CASES if full else PILOT):
        chosen=list(PROFILES) if c in PILOT else selected
        data[c],west[c]=audit(c,chosen)
        for arm in chosen:
            rec=data[c][arm]["record"]
            assert rec["parameters"]==sha(PARAMS)
            assert rec["profile"]==PROFILES[arm]
            if arm=="reedct":assert rec["cover"]==sha(HERE/"reeds45.json")
            live=np.array(rec["island"]["fill_m3"])+np.array(rec["island"]["drain_m3"])
            assert len(live)==5
            data[c][arm]["live_faces"]=int((live>0).sum())
    tag=LABEL if full else LABEL+"-pilot"
    save(tag+"-physical-cases.json",data)
    save(tag+"-western.json",west)
    decision={k:digest(data,k) for k in PROFILES}
    for arm,r in decision.items():
        r["five_active"]=all(data[c][arm]["live_faces"]==5 for c in PILOT)
        r["pass_screen"]&=r["five_active"]
    print(decision,flush=True)
    if not full:
        save(LABEL+"-admission.json",decision)
        return
    assert decision==admission
    summaries(LABEL,selected)
    complete=checks(LABEL,selected)
    simple=previous("grid45-decision")
    old=previous("coupled-physical")
    targets=("network_ec","marsh_ec")
    for arm in selected:
        r=complete[arm]
        compare={k:{m:r[m]-v[m] for m in targets} for k,v in
            (("bend",simple["bend"]),("fullland",old["fullland"]),
             (PROFILES[arm],simple[PROFILES[arm]]))}
        active=all(data[c][arm]["live_faces"]==5 for c in CASES)
        gain=all(x<0 for v in compare.values() for x in v.values())
        r.update(five_active=active,change=compare,improved_over_all=gain,advance=bool(gain and active and r["broad_clear"]))
    complete["both_floors"]=all(complete.get(a,{}).get("advance",False) for a in ("barct","deepct"))
    save(LABEL+"-decision.json",complete)
    additional_checks.check(LABEL,["base","bend",*(PROFILES[a] for a in selected),*selected])


if __name__=="__main__":
    kind=sys.argv[1]
    if kind in ("pilot","review"):
        review(kind=="review")
    else:
        for a in sys.argv[2:]:trial(kind,a)
