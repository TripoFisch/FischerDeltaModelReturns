"""Guard training dates, legacy sensor provenance and matching of paired arms."""

import numpy as np

from archives import BASE, INITIAL, EXTRA, TEST, read, source
from images216 import selected, masks, spectral
from historical import files
from look import catalogue, check_lock, targets


def add(rows, day, item, clock, mode, marks, daily=None):
    if not clock.get(mode, {}).get("supported"):
        return
    state = clock[mode]
    assert day not in rows and marks["qa"][0].shape == (66, 100)
    rows[day] = dict(
        sensor=item[:4],
        stage=state["stage"],
        discharge=state["discharge"],
        daily=daily,
        **marks,
    )
    assert 0 <= rows[day]["discharge"] and np.isfinite(rows[day]["stage"])


def recent(years, mode):
    check_lock(years)
    assert years in (EXTRA, TEST)
    receipts = read(
        BASE / ("extra-sources.json" if years == EXTRA else "test-sources.json")
    )
    items, proof = catalogue(years)
    assert proof == receipts["catalogue"]
    rows = {}
    for d, item in items.items():
        r = receipts["records"][d]
        if "sources" not in r:
            continue
        labels, metadata = targets(item, years)
        assert metadata == r["sources"] and int(d[:4]) in years
        add(rows, d, item["id"], r["clock"], mode, labels)
    return rows


def existing(mode):
    data = read(BASE / "support.json")["time_series"]
    declarations = source("scenes.json")["scenes"]
    rows = {}
    for item in selected():
        key = item["id"]
        record = declarations[key]
        day = record["utc"][:10]
        if day[:4] >= "2020" or not record["eligible"]:
            continue
        assert int(day[:4]) in INITIAL
        ok, edge, wet, receipt = masks(item)
        accepted, alt, light = spectral(item)
        assert receipt == record["source"] and light == record["bands"]
        add(
            rows,
            day,
            key,
            data[record["utc"]],
            mode,
            dict(
                qa=(ok, wet),
                spectral=(ok & accepted, alt),
                agreement=(edge & accepted & (wet == alt), wet),
            ),
        )
    return rows


def legacy(mode):
    old = read(BASE / "older.json")
    rows = {}
    for d, r in files().items():
        entry = old["scenes"][d]
        assert r["checks"] == entry["checks"] and r["utc"] == entry["utc"]
        add(
            rows,
            d,
            r["item"],
            entry.get("clocks", {}),
            mode,
            r["labels"],
            daily=r["daily"],
        )
    return rows


def training(mode="standard"):
    old = legacy(mode)
    previous = existing(mode)
    new = recent(EXTRA, mode)
    used = len(old) >= 8 and len({k[:4] for k in old}) >= 2
    groups = [previous, new] + ([old] if used else [])
    data = {k: v for group in groups for k, v in group.items()}
    assert len(data) == sum(map(len, groups)) and max(data) < "2020"
    return dict(sorted(data.items()))


def inventory():
    out = dict(data={}, study={})
    for mode in ("standard", "seasonal"):
        old = legacy(mode)
        train = training(mode)
        out["study"][mode] = dict(
            eligible_legacy=len(old),
            available_training=len(train),
            legacy_gate=bool(set(old) & set(train)),
            years=sorted(set(k[:4] for k in train)),
        )
        rows = out["data"][mode] = {}
        for k, c in sorted({**train, **old}.items()):
            rows[k] = dict(
                sensor=c["sensor"],
                stage_m=c["stage"],
                discharge_m3s=c["discharge"],
                daily_m3s=c["daily"],
                training=k in train,
                observation={
                    label: [int(m.sum()), int((m & w).sum())]
                    for label in ("qa", "spectral")
                    if label in c
                    for m, w in [c[label]]
                },
            )
    return out


if __name__ == "__main__":
    from archives import emit

    out = inventory()
    print(out["study"])
    for k, v in out["data"]["standard"].items():
        print(
            k,
            round(v["stage_m"], 2),
            round(v["discharge_m3s"], 1),
            v["observation"]["qa"][1],
        )
    emit(out, "training")
