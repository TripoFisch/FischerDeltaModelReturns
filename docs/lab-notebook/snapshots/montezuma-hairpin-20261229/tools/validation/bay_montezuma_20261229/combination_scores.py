"""Matched time, pressure, flow and full regional scoring of the registered combinations."""
from unittest.mock import patch
import json
import sys

import numpy as np

from marsh import HERE,CASES,MC,save
from path_score import load
from pressure_results import measured
from pressure_all import primary
from recheck import verified_load
import additional_checks
import gate_scores as gs
import season_cases
import combination_cases as combos


def summaries(group,arms):
    with patch.object(np,"load",verified_load):
        gs.report(list(arms),group)


def read(name):
    return json.loads((HERE/name).read_bytes())


def checks(group,arms):
    summary=read(group+"-summary.json")
    rows={}
    for c in CASES:
        inputs=load(c)
        data=rows[c]={}
        for arm in ("base","bend","rim",*arms):
            a=gs.actual(c,arm)
            row=measured(c,a,inputs)
            # Per-site, per-band concentrations are preserved in the
            # corresponding standard regional and competitor tables.
            row.pop("concentration")
            record=row["record"]
            if a!="base":
                assert record["prescribed_equal"]
                transfer=record["transfer"]
                remainder=abs(transfer["unaccounted"])/transfer["mass_start"]
                assert remainder<1.e-6
                row["transfer_remainder"]=remainder
                if record["storage"]:
                    assert record["minimum_island_ec"]>=0 and record["island"]["gross_fraction"]<1.e-6
            assert row["continuity"]<1.e-6
            data[arm]=row
    save(group+"-pressure.json",rows)
    allchecks={}
    for arm in ("bend","rim",*arms):
        two=primary(list(rows.values()),arm)
        r=two[arm]
        base=two["base"]
        advance=r["both_wins"]>=4 and r["phase"]<base["phase"] and r["flow"]<base["flow"]
        if arm=="bend":allchecks["base"]=base
        r["pressure_ok"]=advance
        s=read("marsh-delay-summary.json") if arm in ("bend","rim") else summary
        np.testing.assert_allclose(r["flow"],s["nsl_discharge"][arm],atol=1e-8,rtol=0)
        r.update(network_ec=s["all"][arm]["rmse"],marsh_ec=s["marsh"][arm]["rmse"],
                 conditional_checks=s["checks"][arm],broad_clear=advance and s["checks"][arm]["passed"])
        r["gross_marsh_m3"]=sum(z[arm]["record"]["gross_to_marsh_m3"] for z in rows.values())
        r["gross_river_m3"]=sum(z[arm]["record"]["gross_to_river_m3"] for z in rows.values())
        allchecks[arm]=r
        print(arm,[round(float(r[k]),3) for k in ("phase","flow","network_ec","marsh_ec")],
              r["both_wins"],r["broad_clear"])
    return allchecks


def comparisons(result,group,arms):
    p=read("marsh-delay-summary.json")
    prior=read("replay-summary.json")
    old=read("checked-verdicts.json")
    new=read("season-summary.json")
    local=read(group+"-summary.json")
    # Every summary uses identical control pairs, verified by paired_review.
    rows={}
    for arm in ("base","bend","rim","mode","shutdown","reported",*arms):
        name="prior" if arm=="base" else arm
        source=p if name in ("prior","rim","bend") else prior if arm=="mode" else new if arm in ("reported","shutdown") else local
        assert source["all"]["pairs"]==233 and source["marsh"]["pairs"]==17
        assert abs(source["all"]["prior"]["rmse"]-p["all"]["prior"]["rmse"])<1e-8
        item=rows[arm]=dict(network=source["all"][name]["rmse"],marsh=source["marsh"][name]["rmse"],
                  flow=old["nsl_rmse_m3s"]["mode"] if arm=="mode" else source["nsl_discharge"][arm],
                  qual=source["dsm2"]["whole"][name]["mean_rmse"][name])
        if arm!="base" and arm in result:
            np.testing.assert_allclose(item["network"],result[arm]["network_ec"])
    diff={}
    for a in arms:
        compare=["base","bend"]
        if a=="turnsummer":compare+=["shutdown"]
        if a=="turnreport":compare+=["reported"]
        if a in ("turnledger","landledger","fullledger"):compare+=["mode"]
        if a in ("landledger","fullledger","fullland"):compare+=["rim"]
        if a=="fullledger":compare+=["turnledger","landledger","fullland"]
        diff[a]={b:{k:v-rows[b][k] for k,v in rows[a].items()} for b in compare}
        result[a]["network_beats_bend"]=diff[a]["bend"]["network"]<0
        result[a]["overall"]=result[a]["broad_clear"] and result[a]["network_beats_bend"]
    save(group+"-differences.json",dict(means=rows,candidate_minus_reference=diff))


def main(group):
    assert group in ("turning","coupled")
    if group=="coupled":
        season_cases.install()
    combos.install()
    arms=list(combos.TRIALS if group=="turning" else combos.COMBINED)
    summaries(group,arms)
    result=checks(group,arms)
    if group=="turning":
        tests={}
        for a,b in (("spread","spatial"),("sharp","steep")):
            tests[a]=dict(sensitivity=b,met_both=result[a]["broad_clear"] and result[b]["broad_clear"])
        result["decision"]=tests
    else:
        comparisons(result,group,arms)
        additional_checks.check(group,["base","bend","rim","mode","shutdown","reported",*arms])
    save(group+"-physical.json",result)


if __name__=="__main__":
    main(sys.argv[1])
