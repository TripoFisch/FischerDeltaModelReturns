"""Test a diagnostic copy. Never update a received forecast, observation or comparison."""
from contextlib import closing
from pathlib import Path
import argparse
import csv
import json
import sys

ORIGINAL = Path(__file__).resolve().parents[1] / "forecast_evidence_20261231"
sys.path.insert(0, str(ORIGINAL))
import delta  # noqa: E402

CUTOFF = 1798675200


def original():
    """The first report kept names and the DSM2 station errors in its companion CSV."""
    report = json.loads((ORIGINAL/"delta.json").read_bytes())
    with (ORIGINAL/"stations.csv").open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    for card in report["regions"][delta.AREA]:
        card["names"] = {}
        for r in records:
            if r["quantity"] == delta.PARAMETERS[card["parameter"]][1]:
                sid = r["site_id"]
                card["names"][sid] = r["station"]
                row = card["sites"][sid][int(r["day"])-1]
                if len(row) == 4:
                    row.append(float(r["DSM2_comparator_rmse"]))
                assert row[4] == float(r["DSM2_comparator_rmse"])
    return report


def diagnose(rows, names, archived, prepare=delta.prepare):
    clean, daily, stations = prepare(rows, names, CUTOFF)
    # Station display labels use the most recent spelling in the delivered
    # ledger. Verify stable site identifiers and every value independently.
    for current, saved in zip(clean["regions"][delta.AREA], archived["regions"][delta.AREA], strict=True):
        assert set(current["names"]) == set(saved["names"])
        saved["names"] = current["names"]
    assert clean == archived and len(daily) == 42 and len(stations) == 420
    excluded = sorted({(r[3], r[4]) for r in rows if r[1] == "DSM2" and r[5] == "discharge"})[0]
    scenarios = {
        "oneFlowHold": [r for r in rows if not (
            r[1] == "hold" and r[5] == "discharge" and (r[3],r[4]) == excluded)],
        "noSalinityHold": [r for r in rows if (r[1], r[5]) != ("hold", "salinity")],
        "noConductivityDsm2": [r for r in rows if (r[1], r[5]) != ("DSM2", "specific_conductance")],
        "noComparisons": [],
        "damagedDay": [r for r in rows if not (r[1] == "DSM2" and r[5] == "salinity" and r[0] == 7)],
        "duplicate": rows + [next(r for r in rows if r[1]=="DSM2")],
    }
    report = {"baseline":dict(same=True, daily=len(daily), stations=len(stations))}
    for name, test in scenarios.items():
        try:
            result, d, by_site = prepare(test, names, CUTOFF)
        except (KeyError, ValueError, IndexError) as e:
            report[name] = {"error":type(e).__name__}
            continue
        cards = result["regions"][delta.AREA]
        summary = {}
        for card, orig in zip(cards, clean["regions"][delta.AREA], strict=True):
            param = card["parameter"]
            if not card["complete"]:
                summary[param] = "unavailable"
                continue
            assert card["sites"] == orig["sites"] and card["dates"] == orig["dates"]
            assert len(card["days"]) == 14
            for point, before in zip(card["days"], orig["days"]):
                assert {k:v for k,v in point.items() if k != "hold"} == {k:v for k,v in before.items() if k != "hold"}
            summary[param] = dict(DSM2=card["days"][0]["DSM2"]["stations"],
                                  hold=(card["days"][0].get("hold") or {}).get("stations", 0),
                                  pairs=sum(day["pairs"] for day in card["days"]))
        report[name] = dict(data=summary, daily=len(d), stationDays=len(by_site))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("store", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--prior", action="store_true", help="Run the original comparison on the same matched rows")
    args = ap.parse_args()
    rows = delta.collect(args.store, Path("regions"), CUTOFF)
    with closing(delta.contest._read_only(args.store/"ledger"/(delta.AREA+".sqlite"))) as db:
        names = delta.metadata(db, rows)
    archived = original()
    if args.prior:
        from prior import prepare
    else:
        prepare = delta.prepare
    report = diagnose(rows, names, archived, prepare)
    with args.output.open("x") as f:
        json.dump(report, f, indent=2)
        f.write("\n")
    print(json.dumps(report))
