"""Require unique sample identities for every single-vertical observation at Vernalis."""

import sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import transfer_station as tr
from river_sites import emit, inventory
from visit_spread import SINGLE, collect


def unique(rows):
    defects = {}
    for key in ("Activity_ActivityIdentifier", "Result_MeasureIdentifier"):
        counts = Counter(r[key] for r in rows)
        bad = [r for r in rows if not r[key] or counts[r[key]] > 1]
        methods = Counter(r["SampleCollectionMethod_Name"] for r in bad)
        if methods[SINGLE]:
            raise ValueError("Ambiguous target")
        defects[key] = {
            "unique_nonempty": len([k for k in counts if k]),
            "conflicting_records": len(bad),
            "methods": methods,
            "dates": Counter(r["Activity_StartDate"] for r in bad),
        }
    return [r for r in rows if r["SampleCollectionMethod_Name"] == SINGLE], defects


def exact_method(rows):
    subset, _ = unique(rows)
    return collect(subset)


def assess(web):
    _, rows = inventory(web)
    station = [r for r in rows if tr.matching(r)]
    target, defects = unique(station)
    try:
        tr.report(web)
    except ValueError as e:
        if str(e) != "Ambiguous primary key":
            raise
    else:
        raise ValueError("Original ambiguity was not reproduced")
    with patch.object(tr, "collect", exact_method):
        result = tr.report(web)
    result.update(
        identifiers=defects,
        all_method_stop="Ambiguous primary key",
        target_records=len(target),
        non_target_records=len(station) - len(target),
    )
    return result


if __name__ == "__main__":
    data = assess(Path(sys.argv[1]))
    emit(data, Path(sys.argv[2]))
    print({k: v for k, v in data.items() if k not in ("results", "source")})
    for name, d in data["results"].items():
        for sub, z in d.items():
            print(name, sub, z["first_last_date"], z["guards"])
            for group, g in z["groups"].items():
                print(
                    group,
                    g["fixed"]["n"],
                    {
                        mode: [
                            round(r[k], 3)
                            for k in (
                                "joint_coverage",
                                "mean_width",
                                "mae",
                                "interval_score",
                            )
                            if k in r
                        ]
                        for mode, r in g.items()
                    },
                )
