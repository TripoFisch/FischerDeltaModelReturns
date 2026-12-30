"""Assign field and crop support without merging separate agricultural units."""

from functools import lru_cache
import numpy as np
from field_sources import HERE, sha, emit, prior
from farmgrid import read_fields, available, segment
from retention import context
from pixels import SHAPE, POSE
from fixedline import line
from measure import counts, combine
from support import group


@lru_cache(maxsize=4)
def land(year):
    path = dict(available())[year]
    return read_fields(year, path)[0]


@lru_cache(maxsize=4)
def lookup(year):
    v = land(year)
    rows, cols = np.indices(SHAPE)
    ids = v.locate(*POSE * (cols + 0.5, rows + 0.5))
    names = np.full(ids.shape, "-", dtype="<U4")
    names[ids >= 0] = np.array(v.classes)[ids[ids >= 0]]
    return ids, names


@lru_cache(maxsize=4)
def anchor(year=2020):
    fields = land(year)
    on = np.concatenate(
        [fields.locate(*segment(line(), offset)) for offset in (-25, 25)]
    )
    target = np.unique(on[on >= 0])
    if target.size < 2:
        raise ValueError("Field not separated")
    return np.isin(lookup(year)[0], target)


def rice(year):
    years = [k for k in range(2020, year)]
    total = (
        sum((lookup(i)[1] == "R").astype(int) for i in years)
        if years
        else np.zeros(SHAPE, int)
    )
    return total > 0, total >= 2


def samples(entry):
    return {
        **{k: v for k, v in entry["labels"].items() if k != "scene"},
        "strict": (entry["agreement"], entry["labels"]["green_nir"][1]),
    }


def attribution(d, row, now, geography):
    year = int(d[:4])
    any_rice, repeat = rice(year)
    previous = lookup(year - 1)[1] if year > 2020 else np.full(SHAPE, "-")
    same = lookup(year)[1] if year >= 2020 else np.full(SHAPE, "-")
    retrospective = np.any([lookup(k)[1] == "R" for k in range(2020, 2024)], axis=0)
    land0 = geography["reach"] & ~geography["corridor"]
    other = land0 & ~anchor()
    scope = dict(
        canal=geography["corridor"],
        field=land0,
        outer=other,
        unknown=land0 & np.isin(previous, ["-", "X"]),
        prior_rice=land0 & (previous == "R"),
        prior_other=land0 & ~np.isin(previous, ["-", "X", "R"]),
        earlier=land0 & any_rice,
        repeated=land0 & repeat,
        outer_earlier=other & any_rice,
        outer_repeat=other & repeat,
        same=land0 & (same == "R"),
        ever=land0 & retrospective,
    )
    methods = {
        "unchanged": now,
        "wet": now | scope["earlier"],
        "wet_twice": now | scope["repeated"],
        "suppress": now & ~scope["unknown"],
    }
    full = prior("duration")["dates"][d]["windows"]["28"]
    result = dict(
        available=year - 2020 if year > 2020 else 0,
        flow=group(row["discharge"]),
        above=row["stage"] >= 3.89,
        exposed=full["peak_m"] > 3.89 if full["full"] else None,
    )
    for tag, (clear, wet) in samples(row).items():
        attr = {key: counts(clear & domain, wet, now) for key, domain in scope.items()}
        assert np.array_equal(
            np.sum([attr[i] for i in ("prior_other", "prior_rice", "unknown")], axis=0),
            attr["field"],
        )
        result[tag] = dict(
            area=attr,
            alternatives={
                k: counts(clear & land0, wet, method) for k, method in methods.items()
            },
        )
    return result


def totals(rows):
    table = {}
    selections = {
        "earlier_maps": [v for v in rows.values() if v["available"] > 0],
        "all_low": [v for v in rows.values() if v["flow"] == "low"],
        "recent_low": [
            v for v in rows.values() if v["flow"] == "low" and v["available"] > 0
        ],
        "below": [v for v in rows.values() if not v["above"] and v["available"] > 0],
        "missing_flood": [
            v
            for v in rows.values()
            if not v["above"] and v["exposed"] is False and v["available"] > 0
        ],
        "high": [v for v in rows.values() if v["above"]],
    }
    for group0, group_rows in selections.items():
        out = table[group0] = dict(n=len(group_rows))
        if not group_rows:
            continue
        for sensor in ("green_nir", "green_swir", "strict"):
            records = out[sensor] = {}
            for control in ("area", "alternatives"):
                for k in group_rows[0][sensor][control]:
                    merged = [v[sensor][control][k] for v in group_rows]
                    wet = [i[1] / i[0] for i in merged if i[0]]
                    records[k] = dict(
                        counts=np.sum(merged, axis=0).tolist(),
                        mean=np.mean(wet) if wet else None,
                    )
                    if control == "alternatives":
                        records[k]["total"] = combine(merged)["wrong"]
    return table


def run():
    dataset = {d: attribution(d, row, pred, scope) for d, row, pred, scope in context()}
    for d, v in dataset.items():
        expected = prior("retention")["dates"][d]["reach_green_nir"]["now"]
        a = v["green_nir"]["area"]
        assert (np.array(a["canal"]) + np.array(a["field"])).tolist() == expected
    return dict(
        reference=sha(HERE / "land.json"), dates=dataset, summary=totals(dataset)
    )


if __name__ == "__main__":
    rows = run()
    for key, r in rows["summary"].items():
        if r["n"] == 0:
            continue
        print(
            key,
            r["n"],
            {
                k: r["green_nir"][k]["counts"]
                for k in ("field", "earlier", "repeated", "outer", "outer_earlier")
            },
            [
                r["green_nir"][k]["total"]
                for k in ("unchanged", "wet", "wet_twice", "suppress")
            ],
        )
    for d, v in rows["dates"].items():
        if d[:4] == "2023":
            p = v["green_nir"]["area"]
            print(
                d,
                [
                    p[k][3]
                    for k in (
                        "field",
                        "prior_rice",
                        "repeated",
                        "earlier",
                        "same",
                        "outer",
                        "outer_earlier",
                    )
                ],
            )
    emit(rows, "rice")
