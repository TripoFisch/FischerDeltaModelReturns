"""Paired power ratios across the new strip, with strict clock and stage checks."""

from datetime import datetime
import numpy as np
from field_sources import HERE, emit, sha
from radardata import sequence, extract
from radartimes import eligible


def contrast(data, width, shift):
    # Row 62 is the first south-bank cell. Half-cell shifts weight the
    # two partially encountered cells by their areas in linear power.
    x, valid = data
    assert (
        x.shape == valid.shape == (124, 41)
        and width in (1, 3, 10)
        and abs(shift) <= 50.0
    )
    rows = np.arange(len(x))
    split = 62.0 - shift

    def side(start, end):
        weights = np.maximum(0.0, np.minimum(end, rows + 1.0) - np.maximum(start, rows))
        assert abs(weights.sum() - width) < 1.0e-8
        keep = weights > 0
        return (np.where(valid[keep], x[keep], 0.0) * weights[keep, None]).sum(
            axis=0
        ) / width, valid[keep].all(axis=0)

    a, p = side(split - width, split)
    b, q = side(split, split + width)
    ok = p & q
    ok[:2] = False
    ok[-2:] = False
    if not ok.any():
        return dict(n=0, db=None)
    values = 10 * np.log10(a[ok] / b[ok])
    return dict(
        n=int(ok.sum()),
        db=float(np.median(values)),
        negative=int((values < 0).sum()),
        quartiles=np.percentile(values, [25, 75]).tolist(),
    )


def score(data, width):
    center = contrast(data, width, 0.0)
    alternative = [contrast(data, width, k) for k in (-0.5, 0.5)]
    others = [contrast(data, width, i) for i in range(-50, 51) if abs(i) >= 4]
    valid = [s["db"] for s in others if s["n"] >= 0.8 * 37]
    supported = all(t["n"] >= 0.8 * 37 for t in [center, *alternative])
    return dict(
        center=center,
        shift=alternative,
        usable=len(valid),
        rank=float(np.mean(np.array(valid) > center["db"]))
        if valid and supported
        else None,
        support=supported,
        nominal=bool(supported and center["db"] < -3.0),
        robust=bool(supported and all(t["db"] < -3.0 for t in [center, *alternative])),
    )


def checks():
    a = np.ones((124, 41))
    a[:62] = 0.25
    support = a > 0
    for k in (1, 3, 10):
        z = contrast((a, support), k, 0)
        assert abs(z["db"] - 10 * np.log10(0.25)) < 1e-8 and z["n"] == 37
        assert abs(contrast((a[::-1], support), k, 0)["db"] + z["db"]) < 1.0e-8
        assert contrast((a, ~support), k, 0)["db"] is None
    return dict(positive=True, missing=True, reverse=True)


def run():
    dates = eligible()[0]
    results = {}
    for track, key, item in sequence():
        row = dates["selected"][track][key]
        measured = results.setdefault(track, {})[key] = dict(
            id=item["id"],
            hours=row["hours"],
            stage=row["stage"],
            day=str(datetime.fromisoformat(row["time"]).date()),
        )
        flags = []
        for band in ("vv", "vh"):
            x, valid, record = extract(item, band)
            stages = {str(width * 10): score((x, valid), width) for width in (1, 3, 10)}
            measured[band] = dict(source=record, results=stages)
            flags.extend(stages[k] for k in ("30", "100"))
        for rule in ("support", "nominal", "robust"):
            measured[rule] = all(v[rule] for v in flags)

    def paired(rows):
        return (
            len({v["day"] for v in rows}) >= 2
            and any(v["hours"] < 0 for v in rows)
            and any(v["hours"] > 0 for v in rows)
        )

    active = [
        v
        for group in results.values()
        for key, v in group.items()
        if key in ("before", "after")
    ]
    return dict(
        days=sha(HERE / "radar-days.json"),
        tests=checks(),
        dates=results,
        within_day=sum(abs(v["hours"]) <= 24 for v in active),
        qualified={
            k: paired([v for v in active if v[k]])
            for k in ("support", "nominal", "robust")
        },
    )


if __name__ == "__main__":
    study = run()
    print(study["qualified"])
    for track, r in study["dates"].items():
        for k, v in r.items():
            print(
                track,
                k,
                v["day"],
                round(v["stage"], 2),
                [
                    round(v[m]["results"][j]["center"]["db"], 2)
                    for m in ("vv", "vh")
                    for j in ("30", "100")
                ],
                v["robust"],
            )
    emit(study, "radar")
