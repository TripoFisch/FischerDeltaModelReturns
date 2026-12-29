"""A survey-location mixture estimated only from earlier measurements at known flow."""

from __future__ import annotations

import numpy as np
from id_location import signed
from id_sources import archive

from ax_sources import positive, save, sites, waters
from ax_time import prior
from ax_width import width

RULES = {"proportional": 1.0, "fixed_area": 0.0, "wide": 0.4}
BASES = ("registered_m", "closest_m")
NAMES = (
    "prior",
    *[base + "_" + label for base in BASES for label in (*RULES, "unavailable")],
)


class Relation:
    def __init__(self, key, train, env, base):
        self.base = base
        self.key = key
        self.env = env
        self.train = train
        self.ready = False
        self.status = {"prior": len(train), "activated": False}
        if env is None:
            return
        pairs = []
        for i, r in enumerate(train):
            _, w = width(env, key, r, base)
            if w is not None:
                pairs.append((i, signed(r.v), w[0]))
        distinct = len({p[1] for p in pairs})
        widths = len({p[2] for p in pairs})
        self.status.update(covered=len(pairs), offsets=distinct, widths=widths)
        if len(pairs) < 8 or distinct < 2 or widths < 2:
            return
        vals = np.log([w for i, offset, w in pairs])
        self.pooled = float(vals.mean())
        self.signal = np.zeros(len(train))
        # Include unresolved prior positions in the probability denominator.
        for (i, _, _), z in zip(pairs, vals, strict=True):
            self.signal[i] = np.clip(z - self.pooled, -np.log(2.0), np.log(2.0))
        self.q = np.log([r.m.flow for r in train])
        design = np.column_stack((np.ones(len(self.q)), self.q))
        self.slope = np.linalg.lstsq(design, self.signal, rcond=None)[0]
        self.ready = True
        self.status["activated"] = True

    def correction(self, obs, known=False):
        out = np.zeros(len(obs))
        if not self.ready:
            return out
        for i, r in enumerate(obs):
            q = np.log(r.m.flow)
            if not self.q.min() <= q <= self.q.max():
                continue
            weights = np.exp(-0.5 * ((self.q - q) / 0.5) ** 2)
            if weights.sum() < 3.0:
                continue
            baseline = self.slope[0] + self.slope[1] * q
            if known:
                # Explicitly inaccessible target information, reported separately.
                _, w = width(self.env, self.key, r, self.base)
                if w is None:
                    continue
                value = np.clip(np.log(w[0]) - self.pooled, -np.log(2.0), np.log(2.0))
            else:
                value = np.average(self.signal, weights=weights)
            out[i] = (value - baseline) * weights.sum() / (weights.sum() + 4.0)
        return out


def errors(shape, obs, proposals):
    q = np.array([r.m.flow for r in obs])
    a = np.array([r.m.area for r in obs])
    w = np.array([r.m.width for r in obs])
    current = np.log(np.column_stack([shape.area(q) / a, shape.width(q) / w]))
    x, y = current.T
    baseline = np.column_stack([x, y, x - y])
    pred = {"prior": baseline}
    for proposal in proposals:
        z = proposal.correction(obs)
        for key, alpha in RULES.items():
            # A~W keeps depth, A fixed compensates by depth, and A~W^0.4
            # is the wide Manning response at fixed flow, grade and roughness.
            pred[proposal.base + "_" + key] = baseline + z[:, None] * np.array(
                [alpha, 1.0, alpha - 1.0]
            )
        pred[proposal.base + "_unavailable"] = baseline + proposal.correction(
            obs, True
        )[:, None] * np.array([0.4, 1.0, -0.6])
    assert tuple(pred) == NAMES
    assert np.isfinite(list(pred.values())).all()
    return pred


def scores(e):
    return {
        "n": len(e),
        "log": np.sqrt(np.mean(e * e, axis=0)),
        "median": 100.0 * np.median(abs(np.expm1(e)), axis=0),
    }


def combined(d, target):
    m = [scores(e[target]) for e in d]
    if not m:
        return {"n": 0}
    return {
        "n": sum(v["n"] for v in m),
        "sites": len(m),
        "log": np.sqrt(np.mean(np.array([v["log"] for v in m]) ** 2, axis=0)),
        "median": np.median([v["median"] for v in m], axis=0),
    }


def grouped(y, data):
    rng = np.random.default_rng(271229 + y)
    ids = rng.integers(0, len(data), size=(4000, len(data)))
    by = {k: {name: scores(e[name]) for name in NAMES} for k, e in data.items()}
    overall = {}
    for label in NAMES:
        changed = {
            k: e
            for k, e in data.items()
            if np.max(abs(e[label] - e["prior"])) > 1.0e-12
        }
        pooled = combined(list(data.values()), label)
        context = {
            "all": pooled,
            "changed_sites": list(changed),
            "changed": combined(list(changed.values()), label),
            "comparison": combined(list(changed.values()), "prior"),
        }
        orig = np.array([q["prior"]["log"] for q in by.values()])
        new = np.array([q[label]["log"] for q in by.values()])
        gains = np.sqrt(np.mean(orig[ids] ** 2, axis=1)) - np.sqrt(
            np.mean(new[ids] ** 2, axis=1)
        )
        context["loss_over_5"] = np.sum(new > 1.05 * orig, axis=0)
        context["improvement_interval"] = np.quantile(gains, [0.025, 0.975], axis=0)
        overall[label] = context
    return {"by_station": by, "aggregate": overall}


def run():
    from ax_lock import complete

    complete()
    report = {}
    years = {2023: {}, 2024: {}}
    for key in archive():
        train, fit = prior(key)
        if fit is None:
            report[key] = {"n": len(train), "valid": False}
            continue
        masks = waters(sites()[key], 2020) if key in sites() else {}
        proposals = [Relation(key, train, masks.get(0.0), base) for base in BASES]
        report[key] = {
            "valid": True,
            "n": len(train),
            "locations": {p.base: p.status for p in proposals},
        }
        for year, sites_for_year in years.items():
            obs = positive(key, year)
            if not obs:
                continue
            assert not {r.visit for r in train} & {r.visit for r in obs}
            sites_for_year[key] = errors(fit, obs, proposals)
    save("section-training", report)
    for y, d in years.items():
        save("section-" + str(y), grouped(y, d))


if __name__ == "__main__":
    run()
