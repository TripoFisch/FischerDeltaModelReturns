"""Independent radar support from existing station brackets only."""

from datetime import datetime
from pathlib import Path
import sys
from inputs import HERE, MARGIN, digest, read, emit
from california import ZERO


def run():
    photos = read(HERE / "dates.json")
    archive = read(MARGIN / "pairs.json")
    assert digest(MARGIN / "pairs.json") == read(MARGIN / "radar.json")["paired"]
    old = {name for name, match in archive["matches"]}
    cases = {}
    for name, r in archive["receipts"].items():
        t = datetime.fromisoformat(r["utc"])
        assert t.year in (2017, 2019, 2023) and 1 <= t.month <= 5
        used = name in old or any(
            (Path(sys.argv[1]) / (name + "-" + band + ".npz")).is_file()
            for band in ("vv", "vh")
        )
        matches = []
        for day in photos["selected"]:
            photo = photos["observations"][day]
            lag = (t - datetime.fromisoformat(photo["time"])).total_seconds() / 3600.0
            if abs(lag) > 48.0:
                continue
            current = r.get("height", {})
            delta = (
                current["value"] * 0.3048 + ZERO - photo["standard"]["stage"]
                if current.get("supported")
                else None
            )
            ok = delta is not None and abs(delta) <= 0.10
            matches.append(
                dict(
                    date=day,
                    era=photo["era"],
                    flow=photo["class"],
                    hours=lag,
                    difference=delta,
                    level=ok,
                    within_day=ok and abs(lag) <= 24.0,
                    unused=not used,
                )
            )
        if matches:
            cases[name] = dict(track=r["track"], direction=r["state"], matches=matches)
    groups = {}
    for track in sorted({s["track"] for s in cases.values()}):
        primary = {k: [] for k in ("first", "later")}
        wider = {k: [] for k in primary}
        for src in cases.values():
            if src["track"] != track:
                continue
            for pair in src["matches"]:
                if not pair["unused"]:
                    continue
                if pair["within_day"]:
                    primary[pair["era"]].append(pair["date"])
                if pair["level"]:
                    wider[pair["era"]].append(pair["date"])
        passes = all(len(set(values)) >= 2 for values in primary.values())
        groups[str(track)] = dict(
            within_one=primary, within_two=wider, qualified=passes
        )
    return dict(
        source=digest(MARGIN / "pairs.json"),
        input=digest(HERE / "dates.json"),
        candidates=cases,
        groups=groups,
    )


if __name__ == "__main__":
    v = run()
    print(v["groups"])
    emit(v, "radar")
