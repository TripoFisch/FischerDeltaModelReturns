"""Adverse controls on position and source while retaining frozen primary predictions."""

from functools import lru_cache
import numpy as np
from scipy.ndimage import distance_transform_edt, label
from rasterio.features import rasterize
from field_sources import HERE, read, emit, sha
from edge_routes import collect
from pixels import SHAPE, POSE, cases
from rice_budget import lookup
from field_model import predict, predictions, PRIMARY, REFERENCE, digest_maps
from field_scores import compared, summarize
from waterdays import forcing, prepare, SHELF
from redistribution import redistribute, tests


@lru_cache(maxsize=1)
def anchors():
    paths, _ = collect()
    tracks = [t for name in ("ditches", "county-waterway", "tule") for t in paths[name]]
    channels = rasterize(
        [(g, 1) for g in tracks],
        out_shape=SHAPE,
        transform=POSE,
        all_touched=True,
        dtype="uint8",
    ).astype(bool)
    assert channels.any()
    return distance_transform_edt(~channels)


@lru_cache(maxsize=1)
def levels():
    return prepare()


def groups(identifiers, eligible):
    codes = np.zeros_like(identifiers)
    d = np.zeros(codes.shape, float)
    last = 0
    for field in np.unique(identifiers[(identifiers >= 0) & eligible]):
        unit = identifiers == field
        sector = unit & eligible
        raster, n = label(sector)
        codes[sector] = raster[sector] + last
        last += n
        d[sector] = distance_transform_edt(np.pad(unit, 1))[1:-1, 1:-1][sector]
    return codes, d, last


def options(day, base):
    original = base[REFERENCE]
    primary = base[PRIMARY]
    surplus = primary - original
    answer = {REFERENCE: original, PRIMARY: primary}
    opportunities = forcing(day, *levels())
    filled = any(v.crest is not None and v.crest >= SHELF + 0.12 for v in opportunities)
    answer["after_flood"] = primary if filled else original
    if not surplus.any():
        return answer | {k: primary for k in ("boundary", "supply", "isolated")}, dict(
            active=False, filled=filled
        )
    assert int(day[:4]) > 2020 and np.min(surplus) >= 0.0
    defined = lookup(int(day[:4]) - 1)[0]
    ids, depth, n = groups(defined, surplus > 0.0)
    evidence = dict(
        active=True,
        filled=filled,
        parts=n,
        excluded=int(((defined < 0) & (surplus > 0.0)).sum()),
        discrepancy={},
    )
    # Original V/A=(D/2) x², giving mean wet depth D x/2.
    for k, score in {
        "supply": anchors(),
        "isolated": -anchors(),
        "boundary": depth,
    }.items():
        area, delta = redistribute(ids, score, surplus, 0.06 * surplus)
        answer[k] = original + area
        assert (answer[k] >= original).all() and (answer[k] <= 1.0).all()
        evidence["discrepancy"][k] = dict(
            area_m2=100.0 * delta["area"], m3=100.0 * delta["volume"]
        )
    return answer, evidence


def run():
    budgets = read(HERE / "balance.json")["days"]
    ag = read(HERE / "planting.json")
    previous = read(HERE / "policy.json")["days"]
    current = read(HERE / "masks.json")["dates"]
    raw = {}
    earlier = {}
    for station in ("first", "later"):
        for d, row in cases(station).items():
            base = predict(
                d, dict(stage=row["stage"], discharge=row["discharge"]), budgets[d], ag
            )
            models, earlier[d] = options(d, base)
            evaluated = raw[d] = compared(row, models)
            for key in evaluated:
                assert (
                    evaluated[key]["scores"][PRIMARY]
                    == previous[d][key]["scores"][PRIMARY]
                )
    new = {}
    for d, v in predictions():
        assert current[d]["sha256"] == digest_maps(v)
        forecast, status = options(d, v)
        new[d] = dict(sha256=digest_maps(forecast), **status)
    return dict(
        source=sha(HERE / "policy.json"),
        reference=sha(HERE / "masks.json"),
        tests=tests(),
        development=earlier,
        days=raw,
        totals=summarize(raw),
        later=new,
    )


if __name__ == "__main__":
    result = run()
    for s in ("reach_green_nir", "reach_green_swir", "away_green_nir"):
        print(
            s,
            [
                (k, x["wrong"], round(x["fractional_gain"]))
                for k, x in result["totals"][s].items()
            ],
        )
    for d, v in result["later"].items():
        if v["active"]:
            print(d, v["filled"], v["parts"], v["excluded"])
    emit(result, "spatial")
