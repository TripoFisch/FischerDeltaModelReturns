"""Second independent development selector for explicit sections and survey modes."""

import sys
from dataclasses import replace

import numpy as np

from sv_bench import bench_models
from sv_checks import resample, subgroups
from sv_fold import metadata, panels, ready
from sv_measure import observations
from sv_mixing import evaluate
from sv_models import design, year_clock
from sv_score import differences, selection, small, tables
from sv_sources import read, save


class Alternative:
    def __init__(self, site, shape, cut, unique=False):
        self.base = shape
        self.training = shape.training
        t = shape.training
        self.curves, self.notes = bench_models(t)
        obs = observations(site, cut)[2 if unique else 1]
        old = [v for v in obs if v.valid]
        np.testing.assert_array_equal(t.t, [v.m.t for v in old])
        self.residuals = t.y - design(t.x) @ shape.fits["single"][1]
        self.classes = {}
        for key in ("method", "distance"):
            labels = np.array([metadata(v)[key] for v in old])
            self.classes[key] = {}
            names = {}
            for label in np.unique(labels):
                mask = labels == label
                n = int(mask.sum())
                mu = np.median(self.residuals[mask], axis=0) * n / (n + 4.0)
                self.classes[key][str(label)] = (mask, mu)
                names[str(label)] = {"n": n, "shift": mu.tolist()}
            self.notes[key] = names

    def predict(self, target):
        estimates = self.base.predict(target)
        sing = estimates["single"]
        for key, curve in self.curves.items():
            estimates["shape_" + key] = curve.geometry(target.q)
        t = self.training
        estimates["median"] = sing + np.median(self.residuals, axis=0)
        dx = (np.log(target.q)[:, None] - t.x[None, :]) / 0.5
        phase = year_clock(target.t) @ year_clock(t.t).T
        for label, weight in (
            ("flow", -0.5 * dx * dx),
            ("season", -0.5 * dx * dx + 2 * phase),
        ):
            w = np.exp(weight - np.max(weight, axis=1, keepdims=True))
            w /= w.sum(axis=1, keepdims=True)
            for key, options in self.classes.items():
                y = sing.copy()
                for mask, shift in options.values():
                    y += w[:, mask].sum(axis=1, keepdims=True) * shift
                estimates[key + "_" + label] = y
        return estimates

    def oracle(self, g):
        sing = self.base.predict(g.targets)["single"]
        out = {"single": sing}
        for key, options in self.classes.items():
            y = sing.copy()
            for name, (_mask, shift) in options.items():
                y[g.classes[key] == name] += shift
            out["given_" + key] = y
        return out


def names():
    return [
        "shape_" + k
        for k in (
            "rectangle",
            "strip",
            "radius",
            "full",
            "half",
            "storage",
            "shallow",
            "limited",
        )
    ] + ["median", "method_flow", "method_season", "distance_flow", "distance_season"]


def challenge(groups):
    # Missing later class defaults to the single power control. This
    # deliberately unrealistic study is excluded from both selectors.
    summaries = {}
    for g in groups:
        out = g.model.oracle(g)
        errors, _ = differences(g, out)
        for k, v in errors.items():
            summaries.setdefault(k, {})[g.key] = [
                np.mean(v[:, j] ** 2) for j in (0, 1, 2)
            ]
    return {
        k: np.sqrt(np.mean(list(v.values()), axis=0)).tolist()
        for k, v in summaries.items()
    }


def stress(groups, checks):
    changes = {name: [] for name in checks}
    for g in groups:
        lo = g.forecast(0.95)
        hi = g.forecast(1.05)
        for name in checks:
            a, w = (hi[name] - lo[name]).T
            jump = np.abs(w) > np.log(1.5)
            edge = None
            if name.startswith("shape_"):
                edge = g.model.curves[name.removeprefix("shape_")].threshold
            q = g.targets.q
            crossings = (
                (q * 0.95 <= edge) & (q * 1.05 > edge)
                if edge
                else np.zeros(len(q), bool)
            )
            changes[name].append(np.column_stack([a, w, a - w, jump, crossings]))
    summary = {}
    for k, items in changes.items():
        x = np.vstack(items)
        summary[k] = {
            "n": len(x),
            "median_abs_log": np.median(abs(x[:, :3]), axis=0).tolist(),
            "max_abs_log": np.max(abs(x[:, :3]), axis=0).tolist(),
            "jumps": int(x[:, 3].sum()),
            "crossings": int(x[:, 4].sum()),
            "area_declines": int((x[:, 0] < -1.0e-7).sum()),
        }
    return summary


def modules(stage, unique=False):
    by_year, _ = panels(stage, unique)
    cut = 2021 if stage == "development" else 2023
    models = {}
    result = {}
    for year, groups in by_year.items():
        changed = []
        for g in groups:
            if g.key not in models:
                models[g.key] = Alternative(g.key, g.model, cut, unique)
            changed.append(replace(g, model=models[g.key]))
        result[year] = changed
    if not unique:
        save("branches-" + stage, {k: m.notes for k, m in models.items()})
    return result


def work(stage):
    ready(stage)
    by_year = modules(stage)
    clean = modules(stage, True)
    candidates = ["production", *names()]
    if stage == "development":
        together = [g for groups in by_year.values() for g in groups]
        z = selection(tables(together, names=candidates))
        save("challenger", z)
    rng = np.random.default_rng(292026)
    first = read("choice")["best_challenger"]
    challenger = read("challenger")["best_challenger"]
    for year, groups in by_year.items():
        scores = tables(groups, names=[*candidates, first])
        save("alternatives-" + year, scores)
        focus = ["production", first, challenger]
        result = {
            "bootstrap": resample(scores["by_site"], challenger, rng),
            "oracle": challenge(groups),
            "unique": small(tables(clean[year], names=[*candidates, first])),
            "subgroups": subgroups(groups, focus),
            "transport": evaluate(groups, focus),
            "stress": stress(groups, [*candidates, first]),
        }
        save("conditions-" + year, result)
        print(
            year,
            first,
            challenger,
            [(k, round(scores["aggregate"][k]["area"]["rmsle"], 3)) for k in focus],
            flush=True,
        )


if __name__ == "__main__":
    work(sys.argv[1])
