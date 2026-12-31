"""Check the published summaries without access to private forecast inputs."""
import csv
from collections import defaultdict
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_bytes())


def check():
    first = read("initial.json")
    second = read("sealed.json")
    assert first["runs"] == second["runs"]
    assert {k for k, v in first["dependencies"].items() if second["dependencies"][k] != v} == {"compare.py"}
    assert max(row["relative_inventory_residual"] for row in second["runs"].values()) < 1e-7
    with (HERE / "station-errors.csv").open(newline="") as f:
        runs = defaultdict(dict)
        for row in csv.DictReader(f):
            if row["registered"] == row["covered"] == "True" and row["band"] == "full":
                point = (row["case"], row["site"])
                assert row["arm"] not in runs[point]
                runs[point][row["arm"]] = row
    results = read("results.json")
    for key, group in [("verified", runs), ("absent", {s: r for s, r in runs.items()
                                                      if r["channel"]["cohort"] == "absent"}),
                       ("paired_qual", {s: r for s, r in runs.items() if "qual" in r})]:
        for arm, info in results[key]["full"].items():
            got = [r for r in group.values() if arm in r]
            assert len(got) == info["n"]
            assert sum(int(r[arm]["n"]) for r in got) == info["observations"]
            assert abs(mean(float(r[arm]["rms"]) for r in got) - info["rms"]) < 1e-5
            assert all(r[arm]["n"] == r["channel"]["n"] for r in got)
        if key == "paired_qual":
            assert {s for _, s in group} == {"OBI", "MDM", "JER", "ANH"}
        print(key, len(group))
        for label, a, b in [("cell", "cell", "channel"), ("persistence", "channel", "persistence"),
                            ("qual", "channel", "qual")]:
            ratios = [float(r[a]["rms"]) / float(r[b]["rms"]) for r in group.values() if b in r]
            if ratios:
                print(label, "W/T/L", sum(x < .95 for x in ratios), sum(.95 <= x <= 1.05 for x in ratios),
                      sum(x > 1.05 for x in ratios))
        if key == "absent":
            assert not any("qual" in row for row in group.values())
            for keep in (True, False):
                rows = [r for (_, site), r in group.items() if (site == "SSI") == keep]
                print("SSI only" if keep else "without SSI", len(rows),
                      {arm: round(mean(float(r[arm]["rms"]) for r in rows), 2)
                       for arm in ("channel", "cell", "direction", "projected")})


if __name__ == "__main__":
    check()
