"""Paired environmental screen for archived public issues. No fish observations."""
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.validation.forecast_evidence_20261231 import score  # noqa: E402

T, S = "water_temperature", "salinity"
DAYS = set(range(1, 15))


def read_limits():
    path = ROOT / "regions/sf-bay-delta/fishing.toml"
    config = tomllib.loads(path.read_text())["green_sturgeon"]
    assert config["months"] == list(range(1, 13))
    return {T: config["temperature_c"], S: config["salinity_psu"]}


def paired_offers(offers, end):
    """Join both clocks. Never fill gaps across issues, stations, reaches or sources."""
    join = defaultdict(dict)
    for key, offer in offers:
        if key.role != "gauge" or key.parameter not in (T, S) or key.reach not in ("bay", "delta"):
            continue
        group = join[key.source, key.id, key.reach, offer.pub, offer.cycle, offer.version]
        if key.parameter in group:
            raise ValueError("Duplicate series for one issue")
        values = {(s.target, s.t): s for s in offer.samples}
        if len(values) != len(offer.samples):
            raise ValueError("Ambiguous target and observation")
        group[key.parameter] = values
    for (source, site, reach, pub, cycle, version), group in sorted(join.items()):
        if T not in group or S not in group:
            continue
        common = sorted(group[T].keys() & group[S].keys())
        days = {group[T][clock].day for clock in common}
        complete = (pub + 14 * score.DAY <= end and days == DAYS)
        for clock in common:
            temp, salt = group[T][clock], group[S][clock]
            assert temp.day == salt.day and pub == temp.issued == salt.issued
            assert pub < temp.t <= end and pub < temp.target <= end
            yield (complete, source, site, reach, pub, cycle, version, temp, salt)


def indicator(actual, predicted):
    if actual:
        return "hit" if predicted else "miss"
    return "false" if predicted else "outside"


def classify(temp, salt, limits):
    def inside(x, bounds):
        return bounds[0] <= x <= bounds[1]

    measured, predicted = [], []
    boundary = False
    for sample, q in ((temp, T), (salt, S)):
        measured.append(inside(sample.observed, limits[q]))
        predicted.append(inside(sample.observed + sample.error, limits[q]))
        boundary |= any(abs(sample.observed - bound) <= 0.5 for bound in limits[q])
    return dict(joint=indicator(all(measured), all(predicted)),
                temperature=indicator(measured[0], predicted[0]),
                salt=indicator(measured[1], predicted[1])), boundary


def counts(rows, limits):
    c = {name: Counter(dict(hit=0, miss=0, false=0, outside=0))
         for name in ("joint", "temperature", "salt", "away")}
    for *_, temp, salt in rows:
        states, boundary = classify(temp, salt, limits)
        for name, state in states.items():
            c[name][state] += 1
        if not boundary:
            c["away"][states["joint"]] += 1
    return dict(pairs=len(rows), issues=len({r[4:7] for r in rows}), **c)


def report(rows, limits):
    earliest = {}
    sites, days = defaultdict(list), defaultdict(list)
    for row in sorted(rows, key=lambda r: r[4:7]):
        _, source, site, reach, _, _, _, temp, _ = row
        earliest.setdefault((source, site, temp.t), row)
        sites[f"{reach}/{source}/{site}"].append(row)
        days[temp.day].append(row)
    return dict(total=counts(rows, limits), earliest=counts(list(earliest.values()), limits),
                sites={k: counts(v, limits) for k, v in sorted(sites.items())},
                days={k: counts(days[k], limits) for k in sorted(DAYS)})


def main(store):
    as_of = "2026-12-31T00:00:00Z"
    end = int(datetime.fromisoformat(as_of).timestamp())
    limits = read_limits()
    offers = score.entries(store, score.BAY, end - 30 * score.DAY, end, set(), Counter())
    pairs = list(paired_offers(offers, end))
    output = dict(asOf=as_of, limits=limits)
    for complete, name in [(True, "complete"), (False, "partial")]:
        rows = [p for p in pairs if p[0] == complete]
        output[name] = report(rows, limits)
        print(name, output[name]["total"]["pairs"], dict(output[name]["total"]["joint"]),
              list(output[name]["sites"]))
    Path(sys.argv[2]).write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
