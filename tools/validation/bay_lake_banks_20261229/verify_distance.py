"""Verify disjoint assignment, controls and common support."""
from shutil import copyfile
from statistics import mean
import sys

from check_banks import old, HERE, VAL
from excursion import ARMS, selection


def main():
    assert sys.argv[1:] in (["--assemble"],["--public"])
    if sys.argv[1]=="--assemble":
        for c in old.CASES:
            for n in ["control",*ARMS]:
                copyfile(HERE/f"{c}-exchange-{n}.json",HERE/f"{c}-distance-{n}.json")
    old.loads("distance",list(ARMS))
    records=old.read(HERE/"distance-records.json")
    reference=old.read(HERE/"exchange-records.json")
    methods=old.read(HERE/"distance-summary.json")["methods"]
    base=VAL/"bay_reaches_20261229"
    groups={}
    impacts=[]
    for c in old.CASES:
        bank,front,ratios=selection(base/(c+"-replacement.csv"),base/"analogue-shape.csv")
        groups[c]=dict(banks=len(bank),cross=len(front))
        assert records[c]["control"]==reference[c]["control"]
        assert set(ratios)==set(reference[c]["banks_2"]["audit"]["banks"]["geometry"])
        for name in ARMS:
            run=records[c][name]
            b=run["budget"]
            assert run["residual"]<1.e-6 and run["pool"]["minimum"]>=0
            assert b["assimilated"]==0 and abs(b["mass_start"]/records[c]["control"]["budget"]["mass_start"]-1)<1.e-12
            assert abs(run["residual"]-abs(b["unaccounted"]/b["mass_start"]))<1.e-14
            audit=run["audit"]
            assert audit["distance"]["ratio"]==ratios
            if name!="through":
                assert audit["banks"]["geometry"]==bank
                assert audit["banks"]["water_error"]<1.e-4
                assert min(audit["banks"]["initial_mass"],audit["banks"]["final_mass"])>=0
            else:
                assert "banks" not in audit
            if name!="trapped":
                widths=reference[c]["transfer_2"]["audit"]["geometry"]["channels"]
                assert audit["geometry"]["channels"]=={k:widths[k] for k in front}
            else:
                assert "geometry" not in audit
        for k in ("geometry","initial","final","charged","released","maximum","initial_mass"):
            assert records[c]["trapped"]["audit"]["banks"][k]==records[c]["mosaic"]["audit"]["banks"][k]
        for code,x in records[c]["mosaic"]["bands"]["whole"].items():
            if x["n"]<24:
                continue
            gap=x["shift"]-sum(records[c][k]["bands"]["whole"][code]["shift"] for k in ["trapped","through"])
            impacts.append(dict(case=c,site=code,gap=gap))
    assert len(impacts)==233
    table={}
    for name,parent in ARMS.items():
        m=methods[name]
        assert m["cases"]==old.CASES and not m["unsupported_aligned"]
        assert m["bands"]["whole"]["all"]["periods"]==233 and m["aligned"]["whole"]["periods"]==21
        margins=[]
        holds=[]
        changes={}
        for c in old.CASES:
            differences=[]
            for site,v in records[c][name]["bands"]["whole"].items():
                other=reference[c][parent]["bands"]["whole"][site]
                assert v["n"]==other["n"]
                if v["n"]<24:
                    continue
                assert v["prior"]==other["prior"]
                if v["hold"] is not None:
                    holds.append(v)
                margins.append(dict(v,prior=other["after"]))
                differences.append(v["after"]-v["prior"])
            changes[c]=mean(differences)
        assert len(holds)==231 and len(margins)==233
        table[name]=dict(holding=old.aggregate(holds),relative=old.aggregate(margins),changes=changes,
                         august_dgl=records["aug19"][name]["bands"]["d1-2"]["DGL"])
    files=["excursion.py","verify_distance.py","check_banks.py","exchange-records.json",
           "transfer.py","bank_wedge.py","pairing.py","distance-records.json","distance-summary.json"]
    result=dict(arms=table,groups=groups,largest=max(impacts,key=lambda x:abs(x["gap"])),
                checks={k:old.receipt(HERE/k) for k in files})
    if sys.argv[1]=="--assemble":
        old.store("distance-response",result)
    else:
        assert old.read(HERE/"distance-response.json")==result
        print("Excursion checks matched",len(table),len(files))


if __name__=="__main__":
    main()
