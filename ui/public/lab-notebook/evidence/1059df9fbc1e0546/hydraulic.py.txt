"""Same discharge on independently measured visits. Direct power-law control."""

from datetime import datetime
from dataclasses import asdict
from pathlib import Path
import numpy as np
from inputs import OLD, read, emit, digest
from section import singles
from capacity import components
from strips import Section
from conveyance import Conveyance, tests
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement

EXPONENTS = {"manning": 5.0 / 3.0, "chezy": 1.5, "plug": 1.0}


def field(region, quality):
    records, refs = components()
    visits = singles(records, region, quality)
    sample = {}
    for date, row in visits.items():
        q = float(np.median([records[t]["discharge"] for t in row["times"]]))
        assert q > 0.0
        sample[date] = dict(
            discharge=q,
            stage=row["truth"][0],
            width=row["truth"][1],
            area=row["truth"][2],
        )
    previous = read(OLD / "section.json")["comparisons"][
        region + ("_fair" if quality else "")
    ]["record"]
    for date, row in visits.items():
        assert previous[date]["truth"] == row["truth"]
    return sample


def fit(data):
    assert max(data) < "2020"
    x = np.array(
        [[v[k] for k in ("stage", "width", "area", "discharge")] for v in data.values()]
    )
    h, b, a, q = x.T
    record = [
        ChannelMeasurement(
            int(datetime.fromisoformat(d).timestamp()),
            v["discharge"],
            v["area"],
            v["width"],
            v["discharge"] / v["area"],
        )
        for d, v in data.items()
    ]
    law = channel.fit(record)
    assert law.n == len(record)
    integrated = Section.fit(h, b, a)
    parts = {name: Conveyance.fit(integrated, h, q, p) for name, p in EXPONENTS.items()}
    support = dict(q=[float(min(q)), float(max(q))], h=[float(min(h)), float(max(h))])
    return law, integrated, parts, support


def prediction(parameters, q, h=None):
    law, profile, parts, limits = parameters
    out = dict(reference=[law.width(q), law.area(q)])
    diagnostics = {}
    for name, section in parts.items():
        stage = section.level(q)
        out[name] = profile.predict(stage)
        diagnostics[name] = dict(estimate=stage, closed=abs(section.flow(stage) - q))
    if h is not None:
        out["observed_stage"] = profile.predict(h)
    return out, diagnostics


def compare(visits):
    earlier = {k: v for k, v in visits.items() if k[:4] < "2020"}
    later = {k: v for k, v in visits.items() if k[:4] >= "2020"}
    enough = all(
        len(items) >= required and len({d[:4] for d in items}) >= 2
        for items, required in [(earlier, 8), (later, 6)]
    )
    result = dict(first=len(earlier), later=len(later), eligible=enough, passing=[])
    if not enough:
        return result
    model = fit(earlier)
    law, profile, parts, support = model
    result.update(
        law=asdict(law),
        support=support,
        scales={k: p.scale for k, p in parts.items()},
        dates={},
    )
    for d, v in later.items():
        nominal, details = prediction(model, v["discharge"], v["stage"])
        assert prediction(model, v["discharge"])[0] == {
            k: value for k, value in nominal.items() if k != "observed_stage"
        }
        row = result["dates"][d] = dict(
            actual=v,
            fitted=nominal,
            closure=details,
            beyond_q=not support["q"][0] <= v["discharge"] <= support["q"][1],
            beyond_h=not support["h"][0] <= v["stage"] <= support["h"][1],
            errors={},
        )
        for name, (width, area) in nominal.items():
            assert width > 0.0 and area > 0.0
            row["errors"][name] = [
                width - v["width"],
                area - v["area"],
                float(np.log(v["area"] / area)),
            ]
    result["largest_residual"] = max(
        info["closed"]
        for v in result["dates"].values()
        for info in v["closure"].values()
    )
    result["metrics"] = {}

    def error(k):
        return np.array([v["errors"][k] for v in result["dates"].values()])

    control = error("reference")

    def criteria(u):
        return np.array([np.abs(u[:, 0]), np.abs(u[:, 1]), u[:, 2] ** 2])

    for method in ["reference", *EXPONENTS, "observed_stage"]:
        differences = error(method)
        scores = criteria(differences)
        rms = np.sqrt(scores[2].mean())
        gain = criteria(control) - scores
        drop = gain.sum(axis=1) - gain.max(axis=1)
        result["metrics"][method] = dict(
            mae=np.abs(differences).mean(axis=0).tolist(),
            bias=differences.mean(axis=0).tolist(),
            velocity_log_rmse=float(rms),
            gain_without_best=drop.tolist(),
        )
        if method in EXPONENTS and (drop > 0.0).all() and (gain.sum(axis=1) > 0).all():
            result["passing"].append(method)
    return result


def run():
    summary = dict(
        tests=tests(),
        source=digest(OLD / "section.json"),
        reference=digest(Path(channel.__file__)),
        columns=["width_m", "area_m2", "log_speed_ratio"],
        coefficients=EXPONENTS,
        groups={},
    )
    for segment in ("near", "all"):
        for good in (False, True):
            name = segment + ("_fair" if good else "")
            summary["groups"][name] = compare(field(segment, good))
    return summary


if __name__ == "__main__":
    result = run()
    for key, r in result["groups"].items():
        print(key, r["first"], r["later"], r["passing"], r.get("largest_residual"))
        if not r["eligible"]:
            continue
        for m, u in r["metrics"].items():
            print(m, [round(k, 3) for k in u["mae"]], round(u["velocity_log_rmse"], 3))
    emit(result, "hydraulics")
