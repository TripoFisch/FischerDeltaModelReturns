"""Leave-one-winter-out physical cross-section alternatives. No active model edits."""

from collections import defaultdict
import numpy as np
from scipy.optimize import isotonic_regression
from scipy.ndimage import distance_transform_edt

from sources216 import HERE, read, digest, report
from geometry216 import ROOT, relief, masks, geometry
from banks216 import majority, inputs, score

PRIOR = HERE.parent / "delta_flood_onset_20261230"


def records():
    source = ROOT / "floodonset"
    rows = read(HERE / "stage.json")
    direct = {s["when"]: s["measured"] for s in rows["rows"] if s["item"] == "field"}
    evidence = {}
    files = {}
    assignment = defaultdict(list)
    for name in ("height", "flow", "sections"):
        file = source / (name + ".json")
        assert digest(file) in (PRIOR / "inputs.json").read_text()
        files[name] = digest(file)
        for f in read(file)["features"]:
            r = f["properties"]
            at = r["time"]
            if at not in direct:
                continue
            assert r["monitoring_location_id"] == "USGS-11453000"
            if name == "sections":
                assignment[at].append(r)
                continue
            assert r["approval_status"] == "Approved"
            assert float(r["value"]) == direct[at][name]
            evidence.setdefault(at, {}).update({name: r})
    assert len(assignment) == len(direct) == 14
    zero = read(HERE / "reference.json")["forward"]["usgs"]["converted_m"]
    out = {}
    for t, row in sorted(assignment.items()):
        assert len(row) in (1, 2)
        packet = evidence[t]
        assert len({r["field_visit_id"] for r in row + list(packet.values())}) == 1
        assert len({r["measurement_number"] for r in row}) == 1
        assert len({r["channel_name"].lower() for r in row}) == len(row)
        assert all(
            r["channel_flow_unit"] == "ft^3/s"
            and r["channel_width_unit"] == "ft"
            and r["channel_area_unit"] == "ft^2"
            and r["channel_location_distance_unit"] == "ft"
            for r in row
        )
        flux = sum(float(r["channel_flow"]) for r in row)
        assert all(float(r["channel_flow"]) > 0 for r in row)
        assert abs(flux - direct[t]["flow"]) <= 0.02 * direct[t]["flow"]
        offsets = [
            float(r["channel_location_distance"])
            * 0.3048
            * {"Upstream": -1, "Downstream": 1, "AtTheGage": 0}[
                r["channel_location_direction"]
            ]
            for r in row
        ]
        widths = [0.3048 * float(r["channel_width"]) for r in row]
        areas = [0.3048**2 * float(r["channel_area"]) for r in row]
        out[t] = dict(
            stage=0.3048 * direct[t]["height"] + zero,
            discharge=direct[t]["flow"] * 0.028316846592,
            id=row[0]["measurement_number"],
            lower=max(widths),
            upper=sum(widths),
            area=sum(areas),
            area_lower=max(areas),
            offset_m=offsets,
            paired=len(row) > 1,
            aligned=len(set(offsets)) == 1,
            rated=packet["flow"]["measurement_rated"],
            names=[r["channel_name"] for r in row],
        )
    return out, files


def fit(x, y):
    xx, ix, n = np.unique(x, return_inverse=True, return_counts=True)
    v = np.bincount(ix, weights=y) / n
    yy = isotonic_regression(v, weights=n).x
    assert len(xx) >= 2 and np.all(np.diff(yy) >= 0)
    return lambda x: float(np.interp(x, xx, yy))


def section_model(rows, year, arm, quality):
    use = {
        t: v
        for t, v in rows.items()
        if t[:4] != year
        and (
            quality == "all"
            or (quality == "fair" and v["rated"] != "Poor")
            or (quality == "aligned" and v["aligned"])
        )
    }
    assert all(k[:4] != year for k in use) and len(use) > 1
    x = [v[arm] for v in use.values()]
    predictions = {
        k: fit(x, [v[k] for v in use.values()])
        for k in ("lower", "upper", "area", "area_lower")
    }

    def evaluate(q):
        pred = {k: f(q) for k, f in predictions.items()}
        assert (
            pred["lower"] <= pred["upper"] + 1.0e-9
            and pred["area_lower"] <= pred["area"] + 1.0e-9
        )
        return dict(pred, outside=bool(q < min(x) or q > max(x)))

    return evaluate, list(use)


def ranking(surface, mask):
    near = distance_transform_edt(~mask["tule"])
    water = distance_transform_edt(~mask["area"])
    valid = np.isfinite(surface)

    def order(*arrays):
        # Row by row, order by physical distance or connected height. Break
        # ties going west to east. Inaccessible land always goes last.
        rank = np.lexsort((*arrays, ~valid), axis=1)
        r = np.argsort(rank, axis=1)
        assert np.all((r < valid.sum(axis=1, keepdims=True)) == valid)
        return np.where(valid, r, np.inf)

    return dict(
        canal=order(near),
        height=order(near, surface),
        polygon=order(water),
        contour=order(water, surface),
    )


def rows_at_width(rank, width):
    count = round(width / 10.0)
    visible = rank < count
    assert np.all(
        visible.sum(axis=1) == np.minimum(count, np.isfinite(rank).sum(axis=1))
    )
    return majority(visible)


def mean_error(trials, truth, key):
    return float(np.mean([abs(p[key] - truth[day][key]) for day, p in trials.items()]))


def calculate():
    actual, src = records()
    optics = inputs()
    _, m = masks()
    z = relief()["median"]
    s = geometry(z, m)[0]
    ranks = ranking(s, m)
    prior = read(HERE / "transfer.json")
    trials = {"static": {}, "connected": {}}
    for name in list(trials):
        for day, observation in optics.items():
            pred = (
                majority(m["area"])
                if name == "static"
                else majority(s < observation["stage"])
            )
            trials[name][day] = {
                k: score(*observation[k], pred) for k in ("qa", "spectral")
            }
            for k, metrics in trials[name][day].items():
                assert prior["days"][day]["stated"][k][name] == metrics
    fits = {}
    for arm in ("stage", "discharge"):
        for quality in ("all", "fair", "aligned"):
            field = {}
            predictions = {}
            training = {}
            for yr in ("2017", "2019", "2023"):
                evaluate, train = section_model(actual, yr, arm, quality)
                training[yr] = train
                for day, r in actual.items():
                    if day[:4] == yr:
                        field[day] = evaluate(r[arm])
                for day, observation in optics.items():
                    if day[:4] != yr:
                        continue
                    p = predictions[day] = evaluate(observation[arm])
                    for branch in ("lower", "upper"):
                        for strategy, rank in ranks.items():
                            tag = "_".join([arm, quality, branch, strategy])
                            mask = rows_at_width(rank, p[branch])
                            trials.setdefault(tag, {})[day] = {
                                k: score(*observation[k], mask)
                                for k in ("qa", "spectral")
                            }
            fits[arm + "_" + quality] = dict(
                trained=training,
                field=field,
                targets=predictions,
                absolute_error={
                    k: mean_error(field, actual, k)
                    for k in ("lower", "upper", "area", "area_lower")
                },
            )
    summary = {}
    accepted = []
    for tag, by_day in trials.items():
        stats = summary[tag] = {}
        for period in ("2017", "2019", "2023", "high", "low", "all"):
            days = [
                t
                for t, v in optics.items()
                if t[:4] == period
                or period == "all"
                or (period == "high" and v["discharge"] > 100)
                or (period == "low" and v["discharge"] <= 100)
            ]
            assert days
            stats[period] = {}
            for sensor in ("qa", "spectral"):
                n = sum(by_day[t][sensor][0] for t in days)
                err = sum(by_day[t][sensor][4] for t in days)
                stats[period][sensor] = dict(n=n, wrong=err, fraction=round(err / n, 6))
        if tag not in ("static", "connected"):
            if all(
                stats[period][sensor]["wrong"] < summary[base][period][sensor]["wrong"]
                for period in stats
                for sensor in ("qa", "spectral")
                for base in ("static", "connected")
            ):
                accepted.append(tag)
    # Retain per-date counts without exporting thousands of redundant denominators.
    details = {
        tag: {
            day: [pairs["qa"][4], pairs["spectral"][4]] for day, pairs in dates.items()
        }
        for tag, dates in trials.items()
    }
    limit = np.isfinite(s).sum(axis=1) * 10
    return dict(
        source=src,
        measured=actual,
        estimates=fits,
        summary=summary,
        accepted=accepted,
        available_width_m=np.percentile(limit, [0, 50, 100]).tolist(),
        wrong_per_date=details,
        order=["qa", "spectral"],
    )


if __name__ == "__main__":
    assert __debug__
    out = calculate()
    print("passes", len(out["accepted"]), out["accepted"][:5])
    print("width bounds", out["available_width_m"])
    for k, s in out["estimates"].items():
        print(k, s["absolute_error"])
    for tag in (
        "static",
        "connected",
        "stage_all_lower_canal",
        "stage_all_lower_height",
        "discharge_all_lower_canal",
        "discharge_all_lower_height",
    ):
        print(
            tag,
            [round(v["qa"]["fraction"] * 100, 2) for v in out["summary"][tag].values()],
        )
    report(out, "widths")
