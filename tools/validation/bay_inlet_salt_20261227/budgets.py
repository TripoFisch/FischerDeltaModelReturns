"""Reconcile future water, paired salt transport, gauge hold and the two budgets."""
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
NOV = HERE.parent / "bay_november_20261227"
INLET = HERE.parent / "bay_inlet_20261227"
FINITE = HERE.parent / "bay_finite_wave_20261227"
sys.path.insert(0, str(NOV))
import skill

METHODS = {"mean": NOV/"held.npz", "american": INLET/"inlet-american.npz",
           "relay": FINITE/"finite-relay.npz"}


def read_result(name, original, files):
    report = HERE / ("saltwave-"+name+".json")
    r = json.loads(report.read_bytes())
    flow = METHODS[name]
    receipt = NOV/"forcing.json" if name=="mean" else flow.with_suffix(".json")
    sources = [flow,receipt,HERE/"transport.py",NOV/"capture.py",
               HERE.parent/"assimilation/forecast_origin.py"]
    files.extend([report,*sources])
    for p in sources:
        assert skill.digest(p)==r["hashes"][p.name],p
    assert r["inputs"] == len(original["effective_inputs_sha256"]) == 378
    assert r["method"] == name
    assert r["checks"]["pre"] == 2065 and all(k in r["checks"] for k in ("q","v","step"))
    for k in ("origin","end","analysis"):
        assert r[k]==original[k],k
    assert r["prediction_sha256"]["records"]==original["prediction_sha256"]["records"]
    for k in ("initial_state_sha256","branch_state_sha256","analysis_observation_cutoff",
              "identical_before_analysis","branch_record"):
        assert r["pairing"][k]==original["pairing"][k]
    assert r["pairing"]["identical_before_analysis"]
    assert r["pairing"]["analysis_observation_cutoff"]==original["origin"]
    assert r["analysis_mass_check"]["assimilated"]==r["analysis"][0]["salt_added"]
    for label in ("analysis_mass_check","free_mass_check"):
        assert abs(r[label]["unaccounted_over_mass"])<1.e-6
    info = json.loads(receipt.read_bytes())
    np.testing.assert_allclose(r["checks"]["adjustment_m3"], info["applied_volume_change_m3"],atol=.01,rtol=1.e-9)
    return r


def panel(rows, keys):
    cases = [v for v in rows if "hold" in v]
    return dict(overall=skill.breakdown(rows,keys), hold=skill.breakdown(cases,[*keys,"hold"]),
                samples=sum(row["samples"] for row in rows),paired_samples=sum(row["samples"] for row in cases))


def losses(label, group, eligible):
    sites = {k:v["overall"]["all"] for k,v in group["sites"].items()}
    leads = group["overall"]["leads"]
    out = {}
    for name in METHODS:
        def pct(row):
            return float(100*(row[name]["mae"]/row[label]["mae"]-1))
        out[name] = dict(gains=[s for s,v in sites.items() if v["n"] and pct(v)<0],
                site_loss={s:pct(v) for s,v in sites.items() if v["n"]>=eligible and pct(v)>5},
                lead_loss={b:pct(v) for b,v in leads.items() if v["n"]>=eligible and pct(v)>5})
    return out


def evaluate():
    old = json.loads(skill.PREV.read_bytes())
    meta = json.loads(skill.GAUGES.read_bytes())
    assert meta["control_sha256"]==skill.digest(skill.PREV)
    assert meta["verification_sha256"]==old["effective_inputs_sha256"]["verification_observations"]
    assert meta["n_verified"]==len(old["rows"])==166
    files = [Path(__file__),Path(skill.__file__),skill.PREV,skill.GAUGES]
    variants = {key:read_result(key,old,files) for key in METHODS}
    applied = [g["name"] for g in old["analysis"][0]["gauges"] if "innovation" in g]
    assert len(applied)==old["analysis"][0]["used"]==8
    outputs = {}
    for branch in ("free","assimilated"):
        rows = []
        for old_row,*others in zip(old["rows"],*(v["rows"] for v in variants.values()),strict=True):
            assert old_row["samples"]>=48
            row = {k:v for k,v in old_row.items() if k not in ("assimilated","free")}
            for record in others:
                assert all(record[k]==v for k,v in row.items())
            row["original"] = old_row[branch]
            row.update({name:z[branch] for name,z in zip(METHODS,others,strict=True)})
            hold = meta["stations"][row["gauge"]]["hold"]
            if hold is not None:
                t,reading,unit=hold
                assert unit=="uS/cm" and old["origin"]-21600<=t<=old["origin"]
                row.update(hold=reading,age_s=old["origin"]-t)
            rows.append(row)
        keys = ["original",*METHODS]
        groups = {}
        for category,stations in [("held_out",old["held_out"]), ("given",old["given"]), ("used",applied),
                                  ("unused",[g for g in old["given"] if g not in applied])]:
            subset = [r for r in rows if r["gauge"] in stations]
            group = panel(subset,keys)
            group["sites"] = {k:panel([r for r in subset if r["gauge"]==k],keys) for k in stations}
            group["missing"] = [k for k,v in group["sites"].items() if not v["samples"]]
            group["tests"] = losses("original",group,4)
            groups[category] = group
        outputs[branch] = dict(groups=groups,rows=rows)
    budgets = {key:{k:v[k] for k in ("free_mass_check","analysis_mass_check")}
               for key,v in {"original":old,**variants}.items()}
    return dict(results=outputs, budgets=budgets, changes={k:v["checks"] for k,v in variants.items()},
                inputs={str(p.relative_to(HERE.parent).as_posix()):skill.digest(p) for p in files})
