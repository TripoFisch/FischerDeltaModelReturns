"""Verify that the original overflow registrations are preserved and unscored."""
import json
import math
from pathlib import Path


def verify():
    folder = Path(__file__).resolve().parent
    files = sorted(folder.glob("??-??-crest.json"))
    assert len(files)==6
    for f in files:
        row = json.loads(f.read_bytes())
        assert row["day"]==f.name[:5] and row["mode"]=="crest"
        assert row["datum"]["grid"]=="NAVD88" and row["datum"]["version"]=="v8.5.1"
        assert math.isclose(row["datum"]["design_m"],2.1336)
        if not row["solver"]:
            assert row["failure"]
            continue
        terms = row["overflow"]
        assert terms["steps"]==(3984 if row["day"]=="11-19" else 4032)
        assert 0<=terms["submerged"]<=terms["active"]<=terms["steps"]
        assert min(terms["inward_m3"],terms["outward_m3"])>=0.
        assert 0.<=terms["drowned_reduction_index_m3"]<=terms["frozen_free_index_m3"]
        assert terms["reversed_index_m3"]<=terms["frozen_free_index_m3"]
        assert terms["crest_m"]==2.1336
        # The original residual used subtraction. It is invalid for decision-making.
        assert row["opening_difference_m3s"]>=0.
    assert not (folder/"pooled.csv").exists()
    print(len(files),"original receipts preserved without station scoring.")


if __name__=="__main__":
    verify()
