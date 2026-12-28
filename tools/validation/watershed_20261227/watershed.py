"""Reproduce the watershed station inventory and comparisons from frozen paired evidence."""

import csv
import hashlib
import json
from pathlib import Path

import tomllib

HERE = Path(__file__).resolve().parent
REGION = "sf-bay-delta"
CFG = HERE.parents[2] / "regions" / REGION
SOURCES = ["forecast_horizons/stations.json", "field_outlook_20261227/shared.json"]


def station_names():
    names = {}
    for name in ("region", "dsm2", "bay", "coast", "overlays"):
        cfg = tomllib.loads((CFG / (name + ".toml")).read_text("utf8"))
        for group in cfg.values():
            if isinstance(group, list):
                for row in group:
                    if isinstance(row, dict) and "site" in row and "name" in row:
                        names.setdefault(
                            (row.get("source", cfg.get("gauge_source")), row["site"]),
                            row["name"],
                        )
                        names.setdefault((None, row["site"]), row["name"])
    return names


def main():
    names = station_names()
    stamps = {}
    keys = set()
    with (HERE / "watershed.csv").open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "sample",
                "day",
                "baseline",
                "reach",
                "source",
                "site",
                "name",
                "quantity",
                "field",
                "unit",
                "pairs",
                "observations",
                "dates",
                "sturgeon_rmse",
                "other_rmse",
                "p10",
                "p90",
                "better_starts",
                "paired_starts",
            ]
        )
        for source in SOURCES:
            raw = (HERE.parent / source).read_bytes()
            data = json.loads(raw)
            assert data["end"] == 1798351200 and data["start"] == 1795759200
            stamps[source] = hashlib.sha256(raw).hexdigest()
            for sample in ("complete", "regions"):
                for row in data[sample][REGION]:
                    (
                        day,
                        test,
                        reach,
                        agency,
                        site,
                        param,
                        field,
                        unit,
                        n,
                        obs,
                        dates,
                        rmse,
                        other,
                    ) = row[:13]
                    key = (sample, day, test, reach, agency, site, param, field)
                    assert key not in keys and 1 <= day <= 14 and n >= obs > 0
                    keys.add(key)
                    assert (other is None) == (test == "model")
                    stats = []
                    if sample == "complete":
                        p10, p90, issues = row[13:]
                        assert sum(i[1] for i in issues) == n
                        stats = [
                            p10,
                            p90,
                            sum(i[2] < i[3] for i in issues)
                            if other is not None
                            else "",
                            len(issues),
                        ]
                    writer.writerow(
                        [
                            *key[:6],
                            names.get((agency, site), names.get((None, site), "")),
                            param,
                            field,
                            unit,
                            n,
                            obs,
                            dates,
                            rmse,
                            other,
                            *(stats or [""] * 4),
                        ]
                    )
    receipt = {
        "sha256": stamps,
        "rows": len(keys),
        "start": data["start"],
        "cutoff": data["end"],
    }
    (HERE / "receipts.json").write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
