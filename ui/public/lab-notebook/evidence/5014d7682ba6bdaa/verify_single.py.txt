"""Recheck the exact three one-reach trials against earlier controls."""
from shutil import copyfile
from statistics import mean
import sys

from proof import old, HERE, VAL, effects

ARMS = {"cut_only":"205","east_only":"206","west_only":"213"}


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    if sys.argv[1]=="--assemble":
        for c in old.CASES:
            for n in ["control",*ARMS]:
                copyfile(HERE/f"{c}-exchange-{n}.json",HERE/f"{c}-single-{n}.json")
    old.loads("single",list(ARMS))
    records=old.read(HERE/"single-records.json")
    earlier=old.read(VAL/"bay_lake_motion_20261229"/"south-records.json")
    methods=old.read(HERE/"single-summary.json")["methods"]
    combined=old.read(HERE/"exchange-records.json")
    table={}
    discrepancy=[]
    for name,uid in ARMS.items():
        m=methods[name]
        assert m["cases"]==old.CASES and not m["unsupported_aligned"]
        assert m["aligned"]["whole"]["periods"]==21
        assert m["bands"]["whole"]["all"]["periods"]==233
        held=[]
        previous=[]
        all_three=[]
        changes={}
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
            assert set(r["audit"])=={"shear"}
            target=joint["audit"]["shear"]["channels"][uid]
            assert r["audit"]["shear"]["channels"]=={uid:target}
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
        table[name]=dict(changes=changes,holding=old.aggregate(held),
                         relative=old.aggregate(previous),simultaneous=old.aggregate(all_three),
                         august_dgl=records["aug19"][name]["bands"]["d1-2"]["DGL"])
    for c,runs in records.items():
        joint=effects(combined[c],"canal_3")
        singles=[effects(runs,k) for k in ARMS]
        for code,shift in joint.items():
            gap=shift-sum(x[code] for x in singles)
            discrepancy.append(dict(case=c,site=code,gap=gap))
    assert len(discrepancy)==233
    largest=max(discrepancy,key=lambda x:abs(x["gap"]))
    files=["isolate.py","verify_single.py","proof.py","bank_response.py","pressure_run.py",
           "exchange-records.json","single-records.json","single-summary.json"]
    result=dict(arms=table,largest=largest,average=mean(abs(x["gap"]) for x in discrepancy),
                checks={k:old.receipt(HERE/k) for k in files})
    if sys.argv[1]=="--assemble":
        old.store("single-response",result)
    else:
        assert old.read(HERE/"single-response.json")==result
        print("Single reach records matched",len(table),len(files))


if __name__=="__main__":
    main()
