"""Resolve only field histories common to the initial dry and wet bounds."""

from datetime import datetime, date, time, timedelta
from collections import defaultdict
from field_sources import HERE, prior, read, sha, emit
from field_targets import levels
from history import ZONES
from pans import series
from duration import duration
from fieldstore import envelope, Forcing, checks

SHELF = 3.89


def prepare():
    rows = defaultdict(dict)
    values, proof = levels()
    assert proof == read(HERE / "targets.json")["additional"]
    for t, v in values.items():
        rows[t.date()][t] = v
    weather, receipt = series()
    assert receipt == read(HERE / "weather.json")["source"]
    return rows, weather


def forcing(day, rows, weather):
    result = []
    d = date.fromisoformat(day)
    for index in reversed(range(1, 29)):
        prev = d - timedelta(days=index)
        end = datetime.combine(prev + timedelta(days=1), time(), ZONES["standard"])
        source = rows.get(prev, {}) if prev.year == d.year else {}
        h = duration(source, end, 1)
        observations = weather.get(prev, {}) if prev.year == d.year else {}

        def metres(k):
            return observations[k] * 0.001 if k in observations else None

        result.append(
            Forcing(
                prev.toordinal(),
                h.get("peak_m"),
                metres("PRCP"),
                metres("EVAP"),
                metres("thermal"),
            )
        )
    assert all(r.day < d.toordinal() for r in result)
    return result


def run():
    rows, weather = prepare()
    dataset = {}
    for source, dates in [
        ("development", prior("retention")["dates"]),
        ("later", read(HERE / "targets.json")["dates"]),
    ]:
        for d, v in dates.items():
            assert d not in dataset
            history = forcing(d, rows, weather)
            energy = {
                rule: envelope(history, 0.12, SHELF, rule)
                for rule in (
                    "instant",
                    "closed",
                    "linear",
                    "gravity",
                    "pan",
                    "thermal",
                    "rain",
                )
            }
            energy["deep"] = envelope(history, 0.5, SHELF, "pan")
            energy["lower"] = envelope(history, 0.12, SHELF - 0.12, "pan")
            energy["upper"] = envelope(history, 0.12, SHELF + 0.12, "pan")
            dataset[d] = dict(
                period=source, below=v["stage"] < SHELF, stage=v["stage"], energy=energy
            )
    return dict(
        earlier=sha(HERE / "weather.json"),
        targets=sha(HERE / "targets.json"),
        tests=checks(),
        days=dataset,
    )


if __name__ == "__main__":
    receipt = run()
    for day, r in sorted(receipt["days"].items()):
        if day.startswith("2023") and r["below"]:
            print(
                day,
                r["period"],
                {
                    k: round(v["lower"], 2) if v["resolved"] else None
                    for k, v in r["energy"].items()
                },
            )
    for source in ["development", "later"]:
        cohort = [
            v for v in receipt["days"].values() if v["period"] == source and v["below"]
        ]
        print(
            source,
            len(cohort),
            {
                k: sum(v["energy"][k]["resolved"] for v in cohort)
                for k in cohort[0]["energy"]
            },
        )
    emit(receipt, "balance")
