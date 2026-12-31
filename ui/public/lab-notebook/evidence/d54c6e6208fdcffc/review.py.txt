"""Check sealed study evidence and reproduce all decisions without private data."""
from hashlib import sha256
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def sha(name):
    return sha256((ROOT/name).read_bytes()).hexdigest()


def combined(rows):
    n=sum(x["samples"] for x in rows)
    if not n:
        return {"samples":0}
    return {"samples":n,"rms":math.sqrt(sum(x["samples"]*x.get("rms",0.)**2 for x in rows)/n),
            "bias":sum(x["samples"]*x.get("bias",0.) for x in rows)/n}


def close(actual,expected):
    for k,v in expected.items():
        assert math.isclose(actual[k],v,abs_tol=1.e-9,rel_tol=1.e-10)


def check():
    lock=json.loads((ROOT/"sealed.json").read_bytes())
    report=json.loads((ROOT/"comparison.json").read_bytes())
    sources=report["sources"]
    assert sources["seal"]==sha("sealed.json") and sources["station"]=="HBP"
    assert sources["collector"]==sha("archived_gauge.py") and report["program"]==sha("compare.py")
    starts=("aug19","sep03","oct03","oct18","nov02","nov19")
    assert set(lock["cases"])==set(starts)
    for k in starts:
        meta=lock["cases"][k]
        source=meta["source"]
        assert meta["code"]==sha("seasonal.py")
        assert source["channels"]==[82,217,232] and source["pool"]=="clifton_court"
        assert source["water"]["banks_export_max_m3_s"]==0.
        assert max(meta["ec_budget"],meta["temperature_budget"])<1.e-7
        series=sources["records"][k]
        assert series["first"]==source["issue"]+3600 and series["last"]==source["end"]
        assert source["end"]<lock["locked_at"]<=series["source"]["acquired"]
    statuses=[]
    for segment in (6,7):
        for field in ("ec","temperature"):
            name=f"s{segment}_{field}"
            by_date=report["results"][name]
            summary=report["aggregate"][name]
            eligible=[]
            good=covered=won=0
            for k in starts:
                row=by_date[k]
                counts=report["counts"][k][field]
                assert sum(counts.values())==row["expected"]
                assert row["paired"]<=counts.get("used",0)
                for arm in ("channels","pool"):
                    close(row["all_hours"][arm],combined([b[arm] for b in row["days"]]))
                    assert row["paired"]==row["all_hours"][arm]["samples"]
                assert row["eligible"]==(5*row["paired"]>=4*row["expected"])
                if row["eligible"]:
                    eligible.append(k)
                    arms=row["all_hours"]
                    won+=arms["pool"]["rms"]<arms["channels"]["rms"]
                    blocks=[d for d in row["days"] if d["channels"]["samples"]>=18]
                    covered+=len(blocks)
                    good+=sum(d["pool"]["rms"]<d["channels"]["rms"] for d in blocks)
            assert summary["eligible"]==eligible and summary["starts_won"]==won
            assert summary["blocks"]==covered and summary["blocks_won"]==good
            summer=[d for d in eligible if d in starts[:2]]
            fall=[d for d in eligible if d in starts[2:]]
            for group,dates in (("all_starts",starts),("eligible_scores",eligible),
                                ("summer",summer),("fall",fall)):
                for arm in ("channels","pool"):
                    close(summary[group][arm],combined([by_date[d]["all_hours"][arm] for d in dates]))
            sign=None
            if len(eligible)>=4 and summer and fall:
                totals=summary["eligible_scores"]
                sign=(good>covered/2 and won>len(eligible)/2
                      and abs(totals["pool"]["bias"])<abs(totals["channels"]["bias"])
                      and all(summary[group]["pool"]["rms"]<summary[group]["channels"]["rms"]
                              for group in ("eligible_scores","summer","fall")))
            assert summary["passes"]==sign
            statuses.append(sign)
    assert report["all_pass"]==(all(statuses) if None not in statuses else None)
    print("Verified 24 comparisons, 4 matched aggregates and all decisions.")


if __name__=="__main__":
    check()
