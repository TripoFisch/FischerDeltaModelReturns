"""Reproduce budget, coverage, timing, alternative-location and scoring decisions."""
from contextlib import redirect_stdout
from io import StringIO
from math import isclose
from pathlib import Path
from unittest.mock import patch

import verify_island
from verify_high_stage import check
from grade_marsh import (SCORES,OPTIONS,METHODS,SECTIONS,POOLS,EXISTING,
                         read,rows,cases,combine,check_flux)
from tradeoffs import summarize,comparisons


HERE = Path(__file__).resolve().parent


def matched(expected,table):
    for a,b in zip(expected,rows(table),strict=True):
        assert a.keys()==b.keys()
        for k,x in a.items():
            if x is None:
                assert not b[k]
            elif isinstance(x,(str,bool)):
                assert str(x)==b[k]
            else:
                assert isclose(x,float(b[k]),rel_tol=1.e-12,abs_tol=1.e-10)


def verify():
    invariant = {}
    attempts = 0
    for part,variant,key in cases():
        current,original = HERE/key,SECTIONS/variant
        evidence = read(current/"decision.json")
        prior = read(original/"receipt.json")["details"]
        with (patch.object(verify_island,"OPTIONS",OPTIONS),patch.object(verify_island,"HERE",current),
              redirect_stdout(StringIO())):
            verify_island.validate()
        check(current)
        for day,records in read(current/"receipt.json")["details"].items():
            for control in EXISTING:
                assert prior[day][control]==records[control]
            for m in METHODS:
                item = records[m]
                attempts += 1
                if not item["solver"]:
                    assert item["failure"] and m not in evidence
                    continue
                store = item["storage"]
                assert store["variant"]==variant and store["partition"]==part
                check_flux(store)
                for name in POOLS:
                    for contact in ("external","transfer"):
                        c = store[name][contact]
                        values = c["coefficient_in"],c["coefficient_out"]
                        assert invariant.setdefault((name,contact),values)==values
                assert isclose(store["liberty"]["initial_m"],store["liberty_north"]["initial_m"])
        for table,op in SCORES.items():
            scores = [r for m in METHODS if m in evidence for r in op(original,current,m)]
            if scores:
                matched(scores,current/(table+".csv"))
        matched(summarize(list(comparisons(rows(current/"pooled.csv")))),current/"network.csv")
    assert attempts==108 and combine(HERE)==read(HERE/"decision.json")
    print("Checked all 108 attempts, control identities, common station clocks and decisions.")


if __name__=="__main__":
    verify()
