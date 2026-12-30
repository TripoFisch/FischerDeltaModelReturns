"""Confusion budgets and coverage, including empty masks and 30 m aggregation."""

from itertools import product
import numpy as np
from inputs import HERE, emit, digest
from pixels import cases
from channel_grid import make
from support import group

KEYS = ["clear", "water", "false_wet", "missed"]


def counts(visible, wet, placed):
    if not (
        visible.shape == wet.shape == placed.shape
        and all(x.dtype == bool for x in (visible, wet, placed))
    ):
        raise ValueError("Aligned boolean masks required")
    n = int(visible.sum())
    total = int((visible & wet).sum())
    wrong = int((visible & ~wet & placed).sum())
    missed = int((visible & wet & ~placed).sum())
    assert wrong + missed == int((visible & (placed != wet)).sum())
    return [n, total, wrong, missed]


def metrics(raw):
    n, wet, over, miss = [int(i) for i in raw]
    assert 0 <= miss <= wet <= n and 0 <= over <= n - wet
    detected = wet - miss
    assigned = over + detected
    dry = n - wet

    def frac(top, bottom):
        return round(top / bottom, 8) if bottom else None

    return dict(
        counts=list(map(int, raw)),
        wrong=over + miss,
        precision=frac(detected, assigned),
        missed_wet_rate=frac(miss, wet),
        false_wet_rate=frac(over, dry),
        iou=frac(detected, wet + over),
        balanced=round(0.5 * (detected / wet + 1.0 - over / dry), 8)
        if dry and wet
        else None,
    )


def blocks(v):
    n, m = v.shape
    assert n % 3 == 0 and m % 3 == 0
    return v.reshape(n // 3, 3, m // 3, 3).sum(axis=(1, 3))


def combine(raw):
    return metrics(np.sum(list(raw), axis=0).tolist())


def labels(row):
    return dict(
        **row["labels"], agreement=(row["agreement"], row["labels"]["green_nir"][1])
    )


def checks():
    p = np.zeros((3, 3), bool)
    for bits in product([False, True], repeat=9):
        clear = np.array(bits).reshape(3, 3)
        assert blocks(clear) == sum(bits)
        zero = metrics(counts(clear, p, p))
        assert zero["precision"] == zero["iou"] == zero["missed_wet_rate"] == None
        q = counts(clear, ~p, p)
        assert q == [sum(bits), sum(bits), 0, sum(bits)]
    v = counts(~p, np.eye(3, dtype=bool), ~np.eye(3, dtype=bool))
    assert metrics(v)["balanced"] == 0.0 and metrics(v)["iou"] == 0.0
    return dict(patterns=512, empty=True, opposite=True, coarse=True)


def describe(rows):
    area = make().masks
    obs = {}
    for d, r in rows.items():
        labels0 = labels(r)
        a, b, c = (labels0[k][1] for k in ("green_nir", "green_swir", "scene"))
        known = labels0["green_nir"][0]
        assert np.array_equal(known, labels0["scene"][0]) and np.array_equal(
            known, labels0["green_swir"][0]
        )
        domains = {}
        for name, sub in area.items():
            active = known & sub
            stable = blocks(active) == 9
            domains[name] = dict(
                clear=int(active.sum()),
                coarse=int(stable.sum()),
                strict=int((sub & r["agreement"]).sum()),
                disagreement=[int((active & (a != y)).sum()) for y in (b, c)],
                wet=[int((active & v).sum()) for v in (a, b, c)],
                majority=[int((stable & (blocks(v) > 4)).sum()) for v in (a, b, c)],
            )
        obs[d] = dict(
            stage=r["stage"],
            flow=r["discharge"],
            band=group(r["discharge"]),
            domains=domains,
        )
    return obs


if __name__ == "__main__":
    result = dict(
        source=digest(HERE / "first-images.json"),
        sanity=checks(),
        development=describe(cases("first")),
    )
    for key in ("grid", "reach", "lower", "section"):
        vals = [v["domains"][key] for v in result["development"].values()]
        print(
            key,
            sum(v["clear"] for v in vals),
            np.sum([v["wet"] for v in vals], axis=0),
            np.sum([v["disagreement"] for v in vals], axis=0),
        )
    emit(result, "measure")
