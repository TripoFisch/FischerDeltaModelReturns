"""Compare independent station forecasts on the exact earlier DSM2 records."""

import csv
from pathlib import Path
import sys
import json
from station_shape import METHODS
from verify_delivery import write_rows, overview
from grade_transfer import archived, summary


def compare(folder, methods=METHODS):
    names = ("mean", *methods)
    ref = archived("qual.csv")
    comparisons = []
    dense = {}
    with (folder / "stations.csv").open() as src:
        for row in csv.DictReader(src):
            record = dict(
                case=row["case"], site=row["station"], band=row["band"], n=int(row["n"])
            )
            for key in ("hold", *names):
                for suffix in ("", "_mae"):
                    record[key + suffix] = float(row[key + (suffix or "_rmse")])
            match = ref.get((record["case"], record["site"], record["band"]))
            if row["cut"] == "actual" and match is not None:
                assert int(match["n"]) == record["n"]
                assert abs(record["mean"] - float(match["station"])) < 1.0e-6
                assert abs(record["hold"] - float(match["hold"])) < 1.0e-6
                comparisons.append(
                    dict(**record, qual=float(match["qual"]), core=int(match["core"]))
                )
            if record["n"] >= 0.8 * int(row["slots"]):
                tag = "_".join(row[k] for k in ("group", "cut", "band"))
                dense.setdefault(tag, []).append(record)
    assert len(comparisons) == len(ref) == 42
    groups = json.loads((folder / "groups.json").read_bytes())
    out = {}
    for tag, batch in dense.items():
        r = summary(batch, names, "mean")
        for key in names:
            assert abs(r[key]["rmse"] - groups[tag + "_dense"][key]["rmse"]) < 2.0e-6
        out[tag] = r
        if tag.endswith(("actual_five", "actual_whole", "week_week")):
            print(
                tag,
                len(batch),
                *[
                    "%.3f/%.3f(%d,%d)"
                    % (r[k]["rmse"], r[k]["mae"], r[k]["large"], r[k]["beats_hold"])
                    for k in names
                ],
            )
    for band in ("five", "whole"):
        for name in ("all", "core"):
            selected = [
                r
                for r in comparisons
                if r["band"] == band and (name == "all" or r["core"])
            ]
            z = overview(selected, ("qual", "hold", *names), "qual")
            out[band + "_" + name] = z
            print(
                band,
                name,
                len(selected),
                *[
                    "%.3f/%d" % (z[k]["rmse"], z[k]["wins"])
                    for k in ("qual", "hold", *names)
                ],
            )
    write_rows(folder / "matched.csv", comparisons)
    (folder / "comparison.json").write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
