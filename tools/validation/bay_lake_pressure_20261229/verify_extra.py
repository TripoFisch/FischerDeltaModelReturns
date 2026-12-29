"""Recheck the extra width variance against identical controls."""
from shutil import copyfile
from statistics import mean
import sys

from proof import old, HERE, VAL

ARMS = ["width","spacing","period"]


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    if sys.argv[1]=="--assemble":
        for c in old.CASES:
            for n in ["control",*ARMS]:
                copyfile(HERE/f"{c}-exchange-{n}.json",HERE/f"{c}-extra-{n}.json")
    old.loads("extra",list(ARMS))
    records=old.read(HERE/"extra-records.json")
    earlier=old.read(VAL/"bay_lake_motion_20261229"/"south-records.json")
    methods=old.read(HERE/"extra-summary.json")["methods"]
    combined=old.read(HERE/"exchange-records.json")
    table={}

    for name in ARMS:
        m=methods[name]
        assert m["cases"]==old.CASES and not m["unsupported_aligned"]
        assert m["aligned"]["whole"]["periods"]==21
        assert m["bands"]["whole"]["all"]["periods"]==233
        held=[]
        previous=[]
        all_three=[]
        changes={}
        alpha={}
        for case in old.CASES:
            runs=records[case]
            assert runs["control"]==combined[case]["control"]
            joint=combined[case]["canal_3"]
            r=runs[name]
            assert r["residual"]<1.e-6 and r["pool"]["minimum"]>=0
            b=r["budget"]
            assert b["assimilated"]==0
            assert b["mass_start"]==runs["control"]["budget"]["mass_start"]
            assert abs(r["residual"]-abs(b["unaccounted"]/b["mass_start"]))<1.e-14
            assert set(r["audit"])=={"width"}
            terms=r["audit"]["width"]["channels"]
            assert set(terms)=={"205","206","213"}
            for k,x in terms.items():
                assert 0<x["gain"]<=1 and x["seconds"]>0 and x["variance"]>=0
                assert x["prior"]==joint["audit"]["shear"]["channels"][k]["prior"]
                assert x["after"]>=x["prior"]
                assert abs(x["after"]-x["prior"]-x["variance"]*x["seconds"]*x["gain"]/x["speed"])<1.e-8
                alpha.setdefault(k,[]).append(x["extra"])
            comparisons=[]
            for site,row in r["bands"]["whole"].items():
                both=joint["bands"]["whole"][site]
                old_row=earlier[case]["different"]["bands"]["whole"][site]
                assert row["n"]==old_row["n"]==both["n"]
                if row["n"]<24:
                    continue
                assert row["prior"]==old_row["prior"]==both["prior"]
                if row["hold"] is not None:
                    held.append(row)
                previous.append(dict(row,prior=old_row["after"]))
                all_three.append(dict(row,prior=both["after"]))
                comparisons.append(row["after"]-row["prior"])
            changes[case]=mean(comparisons)
        assert len(held)==231 and len(all_three)==len(previous)==233
        table[name]=dict(addition=alpha,changes=changes,holding=old.aggregate(held),
                         relative=old.aggregate(previous),simultaneous=old.aggregate(all_three),
                         august_dgl=records["aug19"][name]["bands"]["d1-2"]["DGL"])
    files=["width_case.py","verify_extra.py","proof.py","bank_response.py",
           "exchange-records.json","extra-records.json","extra-summary.json"]
    result=dict(arms=table,checks={k:old.receipt(HERE/k) for k in files})
    if sys.argv[1]=="--assemble":
        old.store("extra-response",result)
    else:
        assert old.read(HERE/"extra-response.json")==result
        print("Width records matched",len(table),len(files))


if __name__=="__main__":
    main()
