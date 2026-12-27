"""Check the two pinned LTMRdata surveys. Keep individual samples outside the repository."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SHA = "3e1b1a3a0f81e4e0f6ffd3d3da471513c5e1ba2b"
SURVEYS = ("Baystudy", "DJFMP")
REACHES = ("bay", "delta", "river")
PERIODS = ((1980, 2005), (2006, 2015), (2016, 2025))
NAME = "Morone saxatilis"
FIELDS = ["SampleID", "Date", "Datetime", "Station", "Method", "Longitude", "Latitude"]


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    if path.exists():
        assert read(path) == value, path
    else:
        with path.open("xb") as f:
            f.write((json.dumps(value, indent=2, allow_nan=False) + "\n").encode())


def signature(digest):
    return hashlib.sha256(digest).hexdigest()


def pin(folder):
    refs = {}
    for line in (folder / "fetch.jsonl").read_bytes().splitlines():
        meta = json.loads(line)
        f = meta["name"]
        assert f in {s + ".rda" for s in SURVEYS} and f not in refs
        assert meta["url"] == f"https://raw.githubusercontent.com/sbashevkin/LTMRdata/{SHA}/data/{f}"
        assert signature((folder / f).read_bytes()) == meta["sha256"]
        refs[f] = meta
    assert len(refs) == len(SURVEYS)
    return refs


def choose(status, observed, uncertain, empty):
    """A recorded large fish suffices even if another animal was unmeasured."""
    if status:
        return status
    if observed:
        return "detected"
    if uncertain:
        return "uncertain"
    return "empty" if empty else "other"


def support(by_period):
    return len(by_period) == 3 and all(v["n"] >= 200 and v["positive"] >= 20 for v in by_period)


def prepare(df, places):
    import pandas as pd
    import numpy as np
    import fish
    import ltmr

    assert fish.SPECIES["striped_bass"]["taxa"] == NAME and fish.LIFE_STAGE_MM["striped_bass"] == 457
    # Local midnight appears as 00, 07 or 08 UTC. Never read a 2026 catch.
    data = df.loc[
        pd.to_datetime(df.Date).dt.year.between(1980, 2025),
        FIELDS + ["Taxa", "Length", "Count", "Length_NA_flag"],
    ]
    assert data.SampleID.notna().all()
    first = data[FIELDS].drop_duplicates()
    assert not first.SampleID.duplicated().any()
    date = ltmr.local_date(first.Date)
    assert date.str[:4].astype(int).between(1980, 2025).all()
    clock = pd.to_datetime(first.Datetime, utc=True).dt.tz_convert("America/Los_Angeles")
    mismatch = clock.notna() & date.ne(clock.dt.strftime("%Y-%m-%d"))
    missing = first.Station.isna() | first.Method.isna()
    points = [
        places.of(float(x), float(y)) if pd.notna(x) and pd.notna(y) else ("", "")
        for x, y in zip(first.Longitude, first.Latitude)
    ]
    region = [r for _, r in points]
    label = [
        "missing" if lost else "time_conflict" if bad else "outside" if reach not in REACHES else ""
        for lost, bad, reach in zip(missing, mismatch, region)
    ]
    # An explicit zero catch is one valid sample. Unknown lengths are never treated as zero.
    zero = data.Length_NA_flag.eq("No fish caught").fillna(False)
    assert data.loc[zero, "Taxa"].isna().all() and data.loc[zero, "Count"].eq(0).all()
    assert data.loc[~zero, "Taxa"].notna().all()
    null = set(data.loc[zero, "SampleID"])
    conflicts = null.intersection(data.loc[~zero, "SampleID"])
    b = data.loc[data.Taxa.eq(NAME), ["SampleID", "Length", "Count", "Length_NA_flag"]]
    length = pd.to_numeric(b.Length, errors="coerce")
    count = pd.to_numeric(b.Count, errors="coerce")
    ok = np.isfinite(length) & (length > 0) & b.Length_NA_flag.isna()
    known = np.isfinite(count) & (count >= 0)
    hit = known & (count > 0) & ok & (length >= 457)
    ambiguous = (~known) | ((count > 0) & ~ok)
    fractional = (count % 1 != 0) & known
    detected = set(b.loc[hit, "SampleID"])
    uncertain = set(b.loc[ambiguous, "SampleID"])
    expanded = set(b.loc[hit & fractional, "SampleID"])
    # Reconcile every recorded hit with the existing fish-history size split.
    original = set(
        b.loc[
            (count > 0) & length.map(lambda x: fish.life_stage("striped_bass", float(x)) == "adult-size"),
            "SampleID",
        ]
    )
    assert detected == original
    ids = first.SampleID
    status = [
        choose("catch_conflict" if j in conflicts else s, j in detected, j in uncertain, j in null)
        for s, j in zip(label, ids)
    ]
    rows = pd.DataFrame(
        dict(
            sample=ids,
            date=date,
            clock=clock.dt.strftime("%H:%M"),
            station=first.Station,
            method=first.Method,
            lon=first.Longitude,
            lat=first.Latitude,
            area=[a for a, _ in points],
            reach=region,
            status=status,
            fractional=ids.isin(expanded),
        )
    )
    assert not rows["sample"].duplicated().any()
    audit = dict(
        records=len(data),
        samples=len(rows),
        missing_clock=int(clock.isna().sum()),
        conflicting_clock=int(mismatch.sum()),
        missing_station_or_method=int(missing.sum()),
        repeated_id_conflicts=0,
        counts=dict(Counter(status)),
        striped_bass_lines=len(b),
        unknown_size=int((~ok).sum()),
        unknown_quantity=int((~known).sum()),
        recorded_large_samples=len(detected),
        recorded_large_fractional_samples=len(expanded),
        ambiguous_samples=len(uncertain),
        positive_and_ambiguous=len(detected & uncertain),
        empty_samples=len(null - conflicts),
        conflicting_empty=len(conflicts),
        fractional_lines=int(fractional.sum()),
    )
    return rows, audit


def stats(table):
    years = table.date.str[:4].astype(int)
    out = []
    for a, b in PERIODS:
        sub = table.loc[years.between(a, b)]
        valid = sub.loc[sub.status.isin(("detected", "empty", "other"))]
        pos = valid.status.eq("detected")
        out.append(
            dict(
                years=[a, b],
                n=len(valid),
                positive=int(pos.sum()),
                fractional_positive=int(valid.fractional.sum()),
                empty=int(valid.status.eq("empty").sum()),
                uncertain=int(sub.status.eq("uncertain").sum()),
                excluded=len(sub) - len(valid),
                stations=int(valid.station.nunique()),
                dates=int(valid.date.nunique()),
                positive_dates=int(valid.loc[pos, "date"].nunique()),
            )
        )
    return out


def describe(rows):
    methods = sorted(str(m) for m in rows.method.dropna().unique())
    out = {}
    for reach in REACHES:
        part = rows.loc[rows.reach.eq(reach)]
        total = stats(part)
        gears = {m: stats(part.loc[part.method.eq(m)]) for m in methods}
        assert all(sum(g[i]["n"] for g in gears.values()) == r["n"] for i, r in enumerate(total))
        out[reach] = dict(periods=total, eligible=support(total), methods=gears)
    return out


def persist(path, rows):
    # Store the checksum of the uncompressed, deterministic sample table.
    blob = rows.to_csv(index=False, lineterminator="\n").encode()
    if path.exists():
        assert gzip.decompress(path.read_bytes()) == blob
    else:
        with path.open("xb") as f:
            f.write(gzip.compress(blob, mtime=0))
    return signature(blob)


def collect(folder):
    import pandas as pd
    import pyreadr

    sys.path.insert(0, str(HERE.parent / "fish_history"))
    import fish

    assert HERE.parent / "fish_history" == Path(fish.__file__).resolve().parent
    assert fish.SOURCES["ltmrdata-github"]["publish"]
    assert HERE.parents[2] not in folder.resolve().parents
    result = dict(receipts=pin(folder), pandas=pd.__version__, pyreadr=pyreadr.__version__, surveys={})
    places = fish.Places()
    for name in SURVEYS:
        obj = pyreadr.read_r(str(folder / (name + ".rda")))
        assert list(obj) == [name]
        rows, checks = prepare(obj[name], places)
        del obj
        checks["reaches"] = describe(rows)
        checks["samples_sha256"] = persist(folder / (name + ".csv.gz"), rows)
        result["surveys"][name] = checks
        print(name, checks["samples"], checks["counts"], checks["conflicting_clock"], flush=True)
        for reach, info in checks["reaches"].items():
            print(
                reach,
                info["eligible"],
                [(v["positive"], v["n"], v["excluded"]) for v in info["periods"]],
                flush=True,
            )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    save(HERE / "inventory.json", collect(p.parse_args().folder))
