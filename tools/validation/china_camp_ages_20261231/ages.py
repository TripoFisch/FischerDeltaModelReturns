"""Same meter, verification time, target and water sample, at different issue ages."""
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import hashlib
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.china_camp_depth_20261231 import depth  # noqa: E402

score, paired = depth.score, depth.paired
HOUR = 3600
MIDDLE = [24, 120, 252]


def age(sample):
    return 0 if sample.day <= 2 else 1 if sample.day <= 7 else 2


def panel(rows, groups, same=False):
    clocks = defaultdict(lambda: defaultdict(list))
    for full, src, site, reach, pub, cycle, version, temp, salt in rows:
        if not full or (src, site, reach) != ("ndbc", "SCQC1", "bay"):
            continue
        key = temp.t, temp.target, temp.observed, salt.observed, version if same else None
        clocks[key][age(temp)].append((temp, salt, version))
    selected = {}
    for (t, target, _, _, version), offers in clocks.items():
        if not all(g in offers for g in groups):
            continue

        def rank(row):
            temp, _, _ = row
            return abs(temp.target - temp.issued - HOUR * MIDDLE[age(temp)]), temp.issued

        chosen = [min(offers[g], key=rank) for g in groups]
        distance = abs(target - t), target, sum(rank(x)[0] for x in chosen), chosen[0][0].issued
        if t not in selected or distance < selected[t][0]:
            selected[t] = distance, chosen
    return [v[1] for _, v in sorted(selected.items())]


def statistics(rows, groups, limits):
    report = dict(n=len(rows), dates=len({r[0][0].t // score.DAY for r in rows}))
    if not rows:
        return report
    for index, group in enumerate(groups):
        trials = [r[index] for r in rows]
        item = report[str(group)] = dict(issues=len({r[0].issued for r in trials}))
        item["misses"] = sum(paired.classify(t, s, limits)[0]["temperature"] == "miss"
                             for t, s, _ in trials)
        for j, kind in enumerate(["temperature", "salt"]):
            errors = [r[index][j].error for r in rows]
            changes = [abs(r[index][j].error) - abs(r[0][j].error) for r in rows]
            item[kind] = dict(rmse=math.sqrt(sum(x*x for x in errors) / len(errors)),
                              bias=sum(errors) / len(errors), maeChange=sum(changes) / len(errors),
                              fresherCloser=sum(x > 0 for x in changes), tied=sum(x == 0 for x in changes))
    return report


def main(store, ocean, out):
    ref = json.loads(Path(depth.__file__).with_name("results.json").read_bytes())
    assert hashlib.sha256(ocean.read_bytes()).hexdigest() == ref["sha256"]
    data, limits = depth.parse(ocean.read_bytes()), paired.read_limits()
    end = int(datetime.fromisoformat(ref["asOf"]).timestamp())
    offers = score.entries(store, score.BAY, end - 30 * score.DAY, end, set(), Counter())
    rows = list(paired.paired_offers(offers, end))
    results = {}
    for name, groups in [("firstVsMiddle", (0, 1)), ("firstVsLate", (0, 2)), ("all", (0, 1, 2))]:
        for same in (False, True):
            table = results[name + ("SameVersion" if same else "")] = {}
            subset = panel(rows, groups, same)
            depths = [depth.match(data, r[0][0], r[0][1])[1] for r in subset]
            assert all(d is not None and d > 0 for d in depths)
            for key, include in [("all", lambda d: True), ("low", lambda d: d <= 1),
                                 ("mid", lambda d: 1 < d < 1.8), ("high", lambda d: d >= 1.8)]:
                table[key] = statistics([r for r, d in zip(subset, depths) if include(d)], groups, limits)
            print(name, same, [(n, v["n"], v["dates"]) for n, v in table.items()])
    out.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
