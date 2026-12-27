"""Inspect in-sample surface salinity support. No association or predictive test."""

import argparse
from collections import Counter
from pathlib import Path
import gzip
import math
from bass_samples import HERE, SURVEYS, PERIODS, pin, read, signature, save


def overlap(groups):
    common = [(lo, hi) for lo, hi in groups if lo[0] and hi[0]]
    fresh = sum(lo[1] for lo, hi in common)
    salt = sum(hi[1] for lo, hi in common)
    return dict(
        groups=len(groups),
        overlap=len(common),
        fresh_hits=fresh,
        saltier_hits=salt,
        samples=sum(lo[0] + hi[0] for lo, hi in common),
        supported=len(common) >= 10 and min(fresh, salt) >= 5 and fresh + salt >= 20,
    )


def salinity(values):
    """Repeated fish entries must agree on the water measurement."""
    seen = {v for v in values if math.isfinite(v)}
    if not seen:
        return "missing"
    if len(seen) > 1 or any(not math.isfinite(v) for v in values):
        return "conflicting"
    (x,) = seen
    if not 0 <= x <= 45:
        return "invalid"
    return "fresh" if x < 0.5 else "saltier"


def evaluate(folder, name):
    import pandas as pd
    import pyreadr

    csv = folder / (name + ".csv.gz")
    assert (
        signature(gzip.decompress(csv.read_bytes()))
        == read(HERE / "inventory.json")["surveys"][name]["samples_sha256"]
    )
    sample = pd.read_csv(csv, dtype=str, keep_default_na=False)
    records = sample.loc[sample.status.isin(("empty", "other", "detected")) & sample.reach.eq("bay")].copy()
    assert not records["sample"].duplicated().any()
    raw = pyreadr.read_r(str(folder / (name + ".rda")))[name]
    d = raw.loc[
        pd.to_datetime(raw.Date).dt.year.between(1980, 2025), ["SampleID", "Sal_surf"]
    ].drop_duplicates()
    del raw
    d["id"] = d.SampleID.astype(str)
    assert d.id.nunique() == d.SampleID.nunique()
    d["value"] = pd.to_numeric(d.Sal_surf, errors="coerce")
    groups = d.groupby("id", observed=True).value.agg(list)
    assert set(records["sample"]) <= set(groups.index)
    records["salt"] = records["sample"].map({key: salinity(v) for key, v in groups.items()})
    records["month"] = records.date.str[5:7]
    year = records.date.str[:4].astype(int)
    results = []
    for a, b in PERIODS:
        case = records.loc[year.between(a, b)]
        scores = {}
        for gear in ["all", *sorted(case.method.unique())]:
            selected = case if gear == "all" else case.loc[case.method.eq(gear)]
            pair = {}
            counts = Counter()
            hits = Counter()
            for t in selected.itertuples(index=False):
                counts[t.salt] += 1
                hit = t.status == "detected"
                hits[t.salt] += hit
                if t.salt not in ("fresh", "saltier"):
                    continue
                cell = pair.setdefault((t.station, t.method, t.month), [[0, 0], [0, 0]])[
                    int(t.salt == "saltier")
                ]
                cell[0] += 1
                cell[1] += hit
            scores[gear] = dict(
                n=len(selected), counts=dict(counts), hits=dict(hits), paired=overlap(list(pair.values()))
            )
        results.append(dict(years=[a, b], methods=scores))
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    folder = p.parse_args().folder
    assert pin(folder) == read(HERE / "inventory.json")["receipts"]
    result = {name: evaluate(folder, name) for name in SURVEYS}
    save(HERE / "salt-support.json", result)
    for s, rows in result.items():
        for row in rows:
            print(s, row["years"], row["methods"]["all"])
