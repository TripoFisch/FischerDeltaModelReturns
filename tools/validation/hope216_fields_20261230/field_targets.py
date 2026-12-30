"""Preselect dates and reconstruct history without reading new optical labels."""

from datetime import date, datetime, timedelta
from urllib.parse import urlencode
from field_sources import PREVIOUS, sha, read, prior, public, emit
from support import rank
from history import collect, decode, ZONES
from inputs import GAUGE, PRIVATE
from duration import duration
from dates import distinct


def targets():
    prior_dates = prior("dates")
    excluded = distinct()
    fixed = set(prior_dates["selected"])
    candidates = {y: {} for y in range(2020, 2024)}
    data = prior_dates["observations"]
    for d, item in data.items():
        if item.get("reason") != "acquisition cap" or int(d[:4]) not in candidates:
            continue
        assert d not in fixed and d not in excluded and item["class"] == "low"
        assert item["standard"]["supported"] and item["standard"]["discharge"] < 50.0
        assert item["era"] == "later" and 1 <= int(d[5:7]) <= 5 and item["cloud"] < 55
        assert prior_dates["examples"][item["baseline"]]["offset"] is not None
        candidates[int(d[:4])][d] = item["cloud"]
    chosen = sorted(t for y, r in candidates.items() for t in rank(r, 6))
    assert len(chosen) == 24 and all(t in chosen for t in candidates[2023])
    return {d: data[d] for d in chosen}


def missing():
    taken = set()
    for start, packet in prior("duration")["sources"].items():
        active = date.fromisoformat(start)
        while str(active) < packet["end"]:
            taken.add(active)
            active += timedelta(days=1)
    subset = set()
    for key in targets():
        d = date.fromisoformat(key)
        for n in range(29):
            day = d - timedelta(days=n)
            if day.year == d.year and day not in taken:
                subset.add(day)
    while subset:
        a = b = min(subset)
        while b in subset and (b - a).days < 29:
            subset.remove(b)
            b += timedelta(days=1)
        assert a.year == b.year and b.month <= 5
        yield a, b


def levels():
    all_stages, previous = collect()
    assert previous == prior("duration")["sources"]
    new = {}
    for first, stop in missing():
        url = GAUGE + urlencode(
            dict(
                Stations="YBY",
                SensorNums=1,
                dur_code="E",
                Start=str(first),
                End=str(stop),
            )
        )
        data, proof = public(
            url, f"level-{first}.json", 1600000, ("cdec.water.ca.gov",)
        )
        times, n = decode(data, first, stop)
        assert not all_stages.keys() & times.keys()
        new[str(first)] = dict(
            proof, usable=len(times), invalid=n, exclusive_end=str(stop)
        )
        all_stages.update(times)
    return all_stages, new


def run():
    values, records = levels()
    times = targets()
    baseline = read(PREVIOUS / "dates.json")["selected"]
    rows = {}
    for key, r in times.items():
        t = datetime.fromisoformat(r["time"]).astimezone(ZONES["standard"])
        current = r["standard"]
        assert str(t.date()) == key
        nearest = min(abs((date.fromisoformat(k) - t.date()).days) for k in baseline)
        info = rows[key] = dict(
            origin=r["source"],
            time=t.isoformat(),
            stage=current["stage"],
            flow=current["discharge"],
            cloud=r["cloud"],
            closest_prior=nearest,
        )
        assert not any(PRIVATE.glob(r["source"] + "-*.npz"))
        info["data"] = duration(values, t, 28)
    return dict(
        original=sha(PREVIOUS / "dates.json"),
        coverage=sha(PREVIOUS / "duration.json"),
        additional=records,
        dates=rows,
    )


if __name__ == "__main__":
    r = run()
    print(len(r["additional"]), sum(v["usable"] for v in r["additional"].values()))
    for d, row in r["dates"].items():
        a = row["data"]
        print(
            d,
            round(row["flow"], 1),
            round(row["stage"], 2),
            round(a.get("peak_m", 0), 2),
            row["closest_prior"],
            a["full"],
        )
    emit(r, "targets")
