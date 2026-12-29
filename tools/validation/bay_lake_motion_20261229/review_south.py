"""Rebuild the South Delta follow-up on the same unchanged controls."""
from shutil import copyfile
import sys

from recheck import old, HERE

ARMS = {"different":("mixed", "recent"), "uniform":("mixed", "mixed"),
        "turnover":("oldest", "oldest")}


def main():
    assert sys.argv[1:] in (["--assemble"], ["--public"])
    if sys.argv[1] == "--assemble":
        for case in old.CASES:
            for k in ["control",*ARMS]:
                copyfile(HERE/f"{case}-exchange-{k}.json",HERE/f"{case}-south-{k}.json")
    old.loads("south",list(ARMS))
    ref=old.read(HERE/"exchange-records.json")
    records=old.read(HERE/"south-records.json")
    methods=old.read(HERE/"south-summary.json")["methods"]
    pairs={}
    for name,orders in ARMS.items():
        support=[]
        for c in old.CASES:
            row=records[c][name]
            assert records[c]["control"]==ref[c]["control"]
            assert set(row["audit"])=={"cut","west"}
            assert row["residual"]<1e-6 and row["pool"]["minimum"]>=0
            b=row["budget"]
            assert b["assimilated"]==0.
            assert abs(b["mass_start"]/ref[c]["control"]["budget"]["mass_start"]-1.)<1e-12
            assert abs(row["residual"]-abs(b["unaccounted"]/b["mass_start"]))<1e-14
            for label,order in zip(("cut","west"),orders,strict=True):
                v=row["audit"][label]
                expected=ref[c][label+"_"+order]["audit"][label]
                assert v["order"]==order and v["minimum_ec"]>=0 and v["water_error"]<1e-4
                assert all(v[k]==expected[k] for k in ("minimum","maximum","initial","final",
                           "initial_mass","released","entered","prior_release","new_hours"))
            support.extend(v for v in row["bands"]["whole"].values()
                           if v["n"]>=24 and v["hold"] is not None)
        m=methods[name]
        assert m["cases"]==old.CASES and not m["unsupported_aligned"]
        assert m["bands"]["whole"]["all"]["periods"]==233 and len(support)==231
        assert m["aligned"]["whole"]["periods"]==21
        pairs[name]=old.aggregate(support)
    files=["south.py","review_south.py","motion.py","moving_side.py","recheck.py",
           "exchange-records.json","south-records.json","south-summary.json"]
    result=dict(persistence=pairs,receipts={k:old.receipt(HERE/k) for k in files})
    if sys.argv[1]=="--assemble":
        old.store("south-checks",result)
    else:
        assert old.read(HERE/"south-checks.json")==result
        print("South comparison matched",len(methods),len(files))


if __name__=="__main__":
    main()
