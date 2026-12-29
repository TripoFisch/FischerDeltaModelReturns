"""Condition every candidate on supplied measured flow and known UTC time only."""

from __future__ import annotations

import numpy as np
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement
from sv_fold import fit
from sv_models import Targets, design, year_clock
from sv_moon import Alternative

from id_location import signed
from id_sources import STARTS, archive, groups, keyed

STAGES = {"development": (2021, (2021, 2022)), "later": (2023, (2023, 2024))}
LEGAL = (
    "production",
    "order_reverse",
    "id_order",
    "unambiguous",
    "all_channels",
    "single",
    "visit",
    "visit_hinge",
    "visit_center",
    "likely_band",
    "likely_season",
    "shared_slope",
    "days_365",
    "method_flow",
    "gate_signed",
    "gate_tidal",
)
EXTENSIONS = ("constant", "signed", "unsigned", "tidal", "season", "combined")
ORACLES = ("known_band", "known_shared", "composite", "forced_signed", "forced_tidal")
HOURS = (12.4206, 12.0, 23.9345, 25.8193)


def singleton(records):
    return [g[0] for g in groups(records, "measurement").values() if len(g) == 1]


def composite(records):
    # Deliberately unverified. Neither a target nor a ranked candidate.
    result = []
    for series in groups(records, "measurement").values():
        assert len({r.t for r in series}) == 1
        if len(series) == 1:
            result.append(series[0].m)
            continue
        if not all(r.m.width and r.m.area for r in series):
            continue
        a = sum(r.m.area for r in series)
        w = sum(r.m.width for r in series)
        q = sum(r.m.flow for r in series)
        if min(a, w) > 0:
            result.append(ChannelMeasurement(series[0].t, q, a, w, q / a))
    return result


def history(site, cut):
    return [r for r in archive()[site] if r.t < STARTS[cut]]


def valid(v):
    m = v.m
    return m.width and m.area and min(m.width, m.area) > 0 and m.flow != 0


def pack(data):
    return (
        np.array([x.t for x in data]),
        np.array([x.m.flow for x in data]),
        np.log([[x.m.area, x.m.width] for x in data]),
    )


def band(v):
    x = signed(v.v)
    return "unknown" if x is None else str(int(np.floor((x + 25.0) / 50.0)))


def visit_weights(data):
    d = groups(data, "visit")
    return np.array([1.0 / len(d[x.visit]) for x in data])


def weighted(x, y, w, penalty=None):
    scale = np.sqrt(w[:, None])
    a, b = x * scale, y * scale
    if penalty is not None:
        a = np.vstack([a, np.diag(np.sqrt(penalty))])
        b = np.vstack([b, np.zeros((x.shape[1], y.shape[1]))])
    return np.linalg.lstsq(a, b, rcond=None)[0]


def annual(t):
    return year_clock(t)


def wave(t):
    angles = (t / 3600.0)[:, None] * (2 * np.pi / np.array(HOURS)[None, :])
    return np.column_stack([np.sin(angles), np.cos(angles)])


class Storage:
    def __init__(self, points):
        t, q, y = pack(points)
        self.unit = np.median(abs(q))
        self.fits = {}
        w = visit_weights(points)
        for method in EXTENSIONS:
            x = self.basis(t, q, method)
            ridge = np.full(x.shape[1], 4.0)
            ridge[:2] = 0.0
            self.fits[method] = weighted(x, y, w, ridge)
        self.reverse_visits = len(groups([v for v in points if v.m.flow < 0], "visit"))
        self.nvisits = len(groups(points, "visit"))
        self.allowed = (
            self.reverse_visits >= 3 and self.nvisits >= 16 and np.sum(q > 0) >= 8
        )

    def basis(self, t, q, method):
        if method == "constant":
            return np.ones((len(q), 1))
        x = np.arcsinh(q / self.unit)
        columns = [np.ones_like(x), abs(x) if method == "unsigned" else x]
        if method in ("tidal", "combined"):
            columns.append(wave(t))
        if method in ("season", "combined"):
            columns.append(annual(t))
        return np.column_stack(columns)

    def predict(self, t, q, key):
        return self.basis(t, q, key) @ self.fits[key]


class Sections:
    def __init__(self, key, cut, prior):
        self.key = key
        source = history(key, cut)
        one = singleton(source)
        self.train = [v for v in one if v.v.valid]
        self.full = [v for v in one if valid(v)]
        self.initial = prior
        self.shapes = {}
        self.errors = {}
        policies = {
            "order_reverse": [r.m for r in keyed(source[::-1])],
            "id_order": [
                r.m for r in keyed(sorted(source, key=lambda v: v.id, reverse=True))
            ],
            "unambiguous": [r.m for r in one],
            "all_channels": [r.m for r in source],
            "composite": composite(source),
        }
        for k, w in policies.items():
            try:
                self.shapes[k] = channel.fit(w)
            except ZeroDivisionError:
                self.shapes[k] = None
                self.errors[k] = "constant target"
        self.sufficient = (
            all(v for k, v in self.shapes.items() if k != "composite")
            and len(self.train) >= 8
        )
        if not self.sufficient:
            return
        self.alt = Alternative(key, prior, cut)
        self.storage = Storage(self.full)
        t, q, y = pack(self.train)
        w = visit_weights(self.train)
        self.q = q
        self.x = x = np.log(q)
        self.t = t
        self.bands = np.array([band(r) for r in self.train])
        matrix = design(x)
        b = self.shapes["unambiguous"].q_break
        self.knot = (np.log(b),) if b > 0 else ()
        self.beta = {
            "single": weighted(matrix, y, np.ones(len(q))),
            "visit": weighted(matrix, y, w),
            "visit_hinge": weighted(design(x, self.knot), y, w),
        }
        blocks = groups(self.train, "visit").values()
        centers = [
            np.mean(np.column_stack([np.log(z), responses]), axis=0)
            for _, z, responses in map(pack, blocks)
        ]
        core = np.array(centers)
        self.beta["visit_center"] = weighted(
            design(core[:, 0]), core[:, 1:], np.ones(len(core))
        )
        self.labels = np.unique(self.bands)
        cats = (self.bands[:, None] == self.labels[None, :]).astype(float)
        self.code = cats
        # Four observation equivalents shrink narrow-band intercepts.
        resid = y - matrix @ self.beta["single"]
        self.shift = (cats.T @ resid) / (4.0 + cats.sum(axis=0)[:, None])
        self.common = weighted(
            np.column_stack([matrix, cats]),
            y,
            np.ones(len(q)),
            np.r_[0.0, 0.0, np.full(len(self.labels), 4.0)],
        )

    def probabilities(self, t, q, period=False):
        b = np.log(q)[:, None] - self.x[None, :]
        v = -0.5 * (b / 0.5) ** 2
        if period:
            v += 2.0 * annual(t) @ annual(self.t).T
        raw = np.exp(v - v.max(axis=1, keepdims=True))
        return (raw / raw.sum(axis=1, keepdims=True)) @ self.code

    def predicted(self, t, q):
        assert np.min(q) > 0
        x = design(np.log(q))
        alt = self.alt.predict(Targets(t, q))
        pred = {key: alt[key] for key in ("production", "days_365", "method_flow")}
        for name, model in self.shapes.items():
            if model is None:
                continue
            pred[name] = np.log(np.column_stack([model.area(q), model.width(q)]))
        for key, b in self.beta.items():
            z = design(np.log(q), self.knot) if key == "visit_hinge" else x
            pred[key] = z @ b
        p = self.probabilities(t, q)
        pred["likely_band"] = pred["single"] + p @ self.shift
        pred["likely_season"] = (
            pred["single"] + self.probabilities(t, q, True) @ self.shift
        )
        pred["shared_slope"] = x @ self.common[:2] + p @ self.common[2:]
        for key in ("signed", "tidal"):
            storage = self.storage.predict(t, q, key)
            pred["gate_" + key] = (
                storage if self.storage.allowed else pred["production"].copy()
            )
            pred["forced_" + key] = storage
        return pred

    def given(self, t, q, records):
        # Unavailable, post-prediction diagnostics.
        x = design(np.log(q))
        classes = np.array([band(v) for v in records])
        seen = (classes[:, None] == self.labels[None, :]).astype(float)
        return {
            "known_band": x @ self.beta["single"] + seen @ self.shift,
            "known_shared": x @ self.common[:2] + seen @ self.common[2:],
        }

    def quartiles(self):
        q = np.quantile(self.q, [0.25, 0.5, 0.75])
        a = self.predicted(np.full_like(q, self.t.max()), q)
        return {
            k: np.max(abs(np.expm1(a[k] - a["production"])), axis=0).tolist()
            if k in a
            else None
            for k in (
                "order_reverse",
                "id_order",
                "unambiguous",
                "all_channels",
                "composite",
            )
        }


def prepare(cut):
    selected = {}
    support = {}
    for key in archive():
        prior, notes = fit(key, cut)
        summary = {"training": notes["valid"], "enough": False}
        support[key] = summary
        if prior is None:
            summary["reason"] = notes["reason"]
            continue
        x = Sections(key, cut, prior)
        summary.update(
            one=len(x.train),
            unsupported=[k for k, g in x.shapes.items() if g is None],
            enough=bool(x.sufficient),
        )
        if not x.sufficient:
            continue
        summary.update(
            negative=x.storage.reverse_visits,
            visits=x.storage.nvisits,
            activated=bool(x.storage.allowed),
            sensitivity=x.quartiles(),
        )
        selected[key] = x
    return selected, support
