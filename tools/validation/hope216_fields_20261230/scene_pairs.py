"""Pair photographs by calendar before comparisons, without selecting on water."""

from datetime import date, datetime, timezone
from functools import lru_cache
import sys

import numpy as np
from field_sources import HERE, emit, read, sha
from field_lock import frozen
from field_model import geometry
from field_images import cases as new_cases
from waterdays import SHELF, forcing, prepare
from pixels import cases
from rice_budget import rice, samples

PINNED = ("fields-prior.md", "fields-memory.md", "scene_pairs.py", "gate_memory.py")


def sealed():
    stamp = read(HERE / "sequence.json")
    assert stamp["original"] == frozen()
    assert stamp["files"] == {name: sha(HERE / name) for name in PINNED}
    return sha(HERE / "sequence.json")


def duration(first, last):
    return (date.fromisoformat(last) - date.fromisoformat(first)).days


def nearest(d, days):
    return max(
        (t for t in days if d[:4] == t[:4] and 2 <= duration(t, d) <= 28), default=None
    )


@lru_cache(maxsize=1)
def met():
    return prepare()


def category(a, b):
    if a >= SHELF:
        return "retreat" if b < SHELF else "above"
    return "below" if b < SHELF else "advance"


def scenes():
    sealed()
    data = cases("first") | cases("later")
    more = new_cases()
    assert len(data) == 26 and not data.keys() & more.keys()
    data.update(more)
    dates = read(HERE / "balance.json")["days"]
    for d in sorted(data):
        r = data[d]
        assert dates[d]["stage"] == r["stage"]
        prev = nearest(d, data)
        match = data[prev] if prev else None
        pair = dict(previous=prev, group=dates[d]["period"], level=r["stage"])
        steps = []
        if prev:
            history = forcing(d, *met())
            steps = [z for z in history if z.day > date.fromisoformat(prev).toordinal()]
            assert len(steps) + 1 == duration(prev, d)
            pair.update(
                earlier_level=match["stage"],
                lag=len(steps) + 1,
                kind=category(match["stage"], r["stage"]),
                missing_head=sum(v.crest is None for v in steps),
                missing_weather=sum(v.rain is None or v.pan is None for v in steps),
                high=sum(
                    v.crest is not None and v.crest >= SHELF + 0.12 for v in steps
                ),
            )
        yield d, match, r, pair, steps


def movement(stage, precursor, now, mask):
    valid = precursor[0] & now[0] & mask
    n = int(valid.sum())
    if n < 50:
        return dict(n=n)
    last = precursor[1][valid]
    seen = now[1][valid]
    ended = int((last & ~seen).sum())
    started = int((~last & seen).sum())
    wet = int((last & seen).sum())
    dry = int((~last & ~seen).sum())
    assert ended + started + wet + dry == n
    missed = started
    # The open limit drains all previously visible water below the shelf.
    if stage < SHELF:
        missed += wet
    return dict(
        n=n,
        counts=[ended, started, wet, dry],
        persist=wet / (wet + ended) if wet + ended else None,
        hold=started + ended,
        drain=missed + (ended if stage >= SHELF else 0),
    )


def assemble():
    _, land, scope = geometry()
    result = {}
    for d, before, current, pair, _ in scenes():
        detail = result[d] = dict(pair=pair)
        if not before:
            continue
        _, repeat = rice(int(d[:4]))
        control = scope["away"] & land
        sections = dict(
            away=control,
            rice=control & repeat,
            residual=control & ~repeat,
            anchor=scope["anchor"] & land,
            canal=scope["reach"] & ~scope["anchor"] & ~scope["away"],
        )
        table = detail["table"] = {}
        for k, labels in samples(current).items():
            first = samples(before)[k]
            table[k] = {
                name: movement(current["stage"], first, labels, mask)
                for name, mask in sections.items()
            }
    summary = {}
    for era in ("development", "later"):
        cohort = {
            d: x
            for d, x in result.items()
            if "table" in x and x["pair"]["group"] == era
        }
        records = summary[era] = {}
        for kind in ("above", "below", "retreat", "advance"):
            chosen = {d: x for d, x in cohort.items() if x["pair"]["kind"] == kind}
            table = records[kind] = {}
            for key in ("green_nir", "green_swir", "strict"):
                for area in ("away", "rice", "residual", "anchor", "canal"):
                    active = {
                        d: x["table"][key][area]
                        for d, x in chosen.items()
                        if "counts" in x["table"][key][area]
                    }
                    if not active:
                        continue
                    values = list(active.values())
                    lost, added, kept, dry = counts = np.sum(
                        [v["counts"] for v in values], axis=0
                    ).tolist()
                    gains = {d: r["drain"] - r["hold"] for d, r in active.items()}
                    table[key + "_" + area] = dict(
                        days=len(active),
                        years=sorted({d[:4] for d in active}),
                        counts=counts,
                        fraction=kept / (kept + lost) if kept + lost else None,
                        hold_gain=sum(gains.values()),
                        best=max(gains, key=gains.get),
                        remaining=sum(gains.values()) - max(gains.values()),
                    )
    return dict(
        days=result,
        summary=summary,
        columns=["wet to dry", "dry to wet", "wet to wet", "dry to dry"],
        timestamp=sealed(),
        support=sha(HERE / "support.json"),
    )


def tests():
    assert (
        nearest("2022-01-31", ["2022-01-02", "2022-01-03", "2022-01-30", "2022-02-01"])
        == "2022-01-03"
    )
    assert nearest("2023-01-01", ["2022-12-27", "2023-01-01"]) is None
    assert nearest("2022-01-31", ["2022-01-29", "2022-01-07"]) == "2022-01-29"
    mask = np.ones(100, dtype=bool)
    zeros = ~mask
    assert movement(1.0, (mask, mask), (mask, zeros), mask)["counts"] == [100, 0, 0, 0]
    assert movement(1.0, (mask, mask), (mask, zeros), mask)["drain"] == 0
    assert movement(1.0, (mask, mask), (mask, mask), mask)["hold"] == 0
    assert movement(1.0, (mask, mask), (zeros, mask), mask) == dict(n=0)


if __name__ == "__main__":
    tests()
    if "seal" in sys.argv:
        assert (
            not (HERE / "sequence.json").exists()
            and not (HERE / "support.json").exists()
        )
        emit(
            dict(
                utc=datetime.now(timezone.utc).isoformat(),
                original=frozen(),
                files={k: sha(HERE / k) for k in PINNED},
            ),
            "sequence",
        )
        print(sealed())
    elif "test" not in sys.argv:
        r = assemble()
        for group in r["summary"]:
            print(group, r["summary"][group]["retreat"].get("strict_away"))
        emit(r, "pairs")
