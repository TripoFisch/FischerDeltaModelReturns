"""Score routing alternatives on the same independent gauge readings as the issued forecast."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger

from assess import paired, save, scope, score, tables
from predict import DAY, END, START


def evaluate(source, observation, output):
    with closing(contest._read_only(observation)) as measurements:
        stats, audit = score(source, measurements)
        obs = contest._Observations(measurements)
        fits = defaultdict(Counter)
        for line in source.read_text().splitlines():
            row = json.loads(line)
            area = scope(row)
            fits[area]["all"] += 1
            fits[area]["supported"] += int(bool(row["fit"]))
            if row["issue"] < START + 27 * DAY or row["pub"] + DAY > END:
                continue
            key = row["source"], row["site"], row["param"]
            _, times, values = ledger._readings(obs, *key, None, START, END)
            use = (times <= END) & np.isfinite(values)
            checks = paired(row, times[use], values[use])
            for measured, (distance, target, i, actual) in checks.items():
                if target > row["pub"] + DAY:
                    continue
                assert abs(target - measured) == distance <= 1800
                key = (area, row["param"], "newest", row["source"], row["site"])
                bucket = stats.setdefault(key, dict(times=set(), starts=set(), pairs=0, errors=defaultdict(list)))
                bucket["times"].add(measured)
                bucket["starts"].add(row["issue"])
                bucket["pairs"] += 1
                for name, series in row["forecast"].items():
                    bucket["errors"][name].append(series[i] - actual)
    stations, summary = tables(stats)
    output.mkdir(exist_ok=False)
    save(output / "sites.csv", stations)
    save(output / "summary.csv", summary)
    report = dict(frozen_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), captures=audit, fits=fits)
    (output / "support.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(report)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("forecasts", type=Path)
    p.add_argument("observations", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    evaluate(args.forecasts, args.observations, args.output)
