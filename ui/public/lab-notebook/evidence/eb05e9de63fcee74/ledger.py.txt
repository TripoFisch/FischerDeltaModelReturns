"""Recompute the two inlet scenarios and their paired daily errors without fitting again."""
from pathlib import Path
import json
import numpy as np
import section
from section import four
import carry
import paired

HERE = Path(__file__).resolve().parent
BASE = section.FLOOD


def evaluate():
    control = paired.read(paired.STORM)
    origin = control["origin"]
    earlier = BASE/"mrz-resolved.json"
    ref = paired.read(earlier)
    holds = carry.PREV/"gauges.json"
    hold = {k:v["hold"] for k,v in paired.read(holds)["stations"].items()}
    matched = paired.common(control["rows"],ref["rows"],hold,origin,same_flow=False)
    assert len(matched)==58
    for row in matched:
        row["single"] = row.pop("candidate")
    files = [Path(__file__),Path(carry.__file__),Path(paired.__file__),paired.STORM,
             holds,earlier,BASE/"mrz-resolved.npz",section.BRIDGE]
    with np.load(BASE/"mrz-resolved.npz",allow_pickle=False) as f:
        water = dict(f)
    t = water["t"]
    prior = t<=origin
    old = water["old"]
    surface = four.forecast(t[prior],old[prior],t[~prior],"mrz-resolved")
    np.testing.assert_allclose(surface,water["new"][~prior],rtol=0,atol=1.e-7)
    out = {}
    for label in section.MODES:
        record, raw = HERE/(label+".json"),HERE/(label+".npz")
        test = paired.read(record)
        sources = [Path(mod.__file__) for mod in
                   (section,four,four.spring,four.hours,four.engine,four.boundary)]
        sources.extend([raw,paired.STORM,section.BRIDGE,section.MRZ])
        assert test["sha256"]==paired.hashes(sources)
        files.extend([record,*sources])
        for k in ("origin","end","analysis","held_out","own_water_sha256"):
            assert test[k]==control[k]==ref[k]
        for key in ("initial_state_sha256","branch_state_sha256","analysis_observation_cutoff"):
            assert test["pairing"][key]==control["pairing"][key]==ref["pairing"][key]
        assert test["pairing"]["identical_before_analysis"]
        with np.load(raw,allow_pickle=False) as f:
            trace=dict(f)
        for k in ("t","old","qin","qout","prior"):
            assert np.array_equal(water[k],trace[k])
        assert np.array_equal(old[prior],trace["new"][prior])
        excess=section.adjustment(origin,t[~prior],label)
        for a,b in [(surface,trace["surface"]),(excess,trace["excess"]),
                    (surface+excess,trace["new"][~prior])]:
            np.testing.assert_allclose(a,b,rtol=0,atol=1.e-7)
        data=paired.common(control["rows"],test["rows"],hold,origin,same_flow=False)
        for row,trial in zip(matched,data,strict=True):
            assert (row["gauge"],row["lead_day"],row["measured"])==(trial["gauge"],trial["lead_day"],trial["measured"])
            row[label]=trial["candidate"]
        coast=carry.boundary(origin,trace)
        budgets=paired.balance(test)
        assert all(abs(s)<1.e-6 for s in budgets.values())
        deltas={k:test[k+"_mass_check"]["in"]-control[k+"_mass_check"]["in"] for k in ("free","analysis")}
        assert all(abs(delta-coast["change"])<1.e-8*coast["old"]["in_ec_volume"] for delta in deltas.values())
        out[label]=dict(coast=coast,budgets=budgets,counter_changes=deltas,
                        excess_mean=float(excess.mean()),excess_range=[float(excess.min()),float(excess.max())])
    scores=paired.summary(matched,["assimilated","single",*section.MODES,"hold"],control["held_out"])
    groups={**scores["sites"],**scores["leads"]}
    for label in section.MODES:
        changes={k:v[label]["mae"]/v["assimilated"]["mae"]-1 for k,v in groups.items() if v["n"] and k!="14-14"}
        out[label]["regressions"]={k:v for k,v in changes.items() if v>.05}
    return dict(scores=scores,inlet=out,sha256=paired.hashes(files))


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
