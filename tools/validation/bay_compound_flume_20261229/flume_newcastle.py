"""Reconstruct the six Newcastle section tests without redistributing the tables."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from pypdf import PdfReader

from flume_archives import document
from flume_geometry import Shape
from flume_guard import on_survey
from flume_measurements import ROUGH, G
from flume_physics import calibrate
from flume_scores import (
    current,
    partition,
    physical,
    pooled,
    score_card,
    short,
    slice_info,
    summary,
)
from flume_sources import read, save

SITES = ("N1", "N2", "N3", "N4", "N5", "N6")
NOBS = (14, 11, 21, 7, 22, 10)
MAIN = 0.400
SIDE = 0.767


@dataclass(frozen=True)
class Record:
    sec: Shape
    data: np.ndarray
    center: int
    bench: int
    head: float
    page: int
    has_ceiling: bool

    def froude(self):
        h, q, _ = self.data.T
        a, w = self.sec.wet(h).totals()
        return (q / a) / np.sqrt(G * a / w)


def survey(key, z, slope):
    # The outer rough strips lie on raised beds. The vertical walls at
    # the steps belong to the center below the crest. Above it the two
    # surfaces share vertical contact, with walls only on the outside.
    edges = [[0, MAIN, 0.0, 0.0]]
    for _ in range(2):
        edges.extend([[0, 0.0, 0.0, z], [1, SIDE, z, z], [1, 0.0, z, 1.0]])
    sec = Shape(key, np.array(edges), np.array([z, z]), MAIN, slope)
    h = np.array([0.0, z / 2, z, z + 0.001, z + 0.04])
    a, w = sec.wet(h).totals()
    np.testing.assert_allclose(a, MAIN * h + 2 * SIDE * np.maximum(h - z, 0.0))
    np.testing.assert_allclose(w, MAIN * (h > 0) + np.where(h > z, 2 * SIDE, 0.0))
    return sec


@lru_cache
def parsed():
    pdf = PdfReader(document("wark")[0])
    results = {}
    for ix, key in enumerate(SITES):
        page = 495 + ix // 2
        text = " ".join(pdf.pages[page - 1].extract_text().split())
        tag = f" {ix + 1:02d} {NOBS[ix]} "
        assert text.count(tag) == 1
        raw = text.split(tag)[1]
        until = raw.split("0.767 0.400 0.767 ")
        z = np.array(until[0].split(), dtype=float).reshape(-1, 3)
        assert len(z) == NOBS[ix]
        assert np.all((z[:, 0] > 0.02) & (z[:, 0] < 0.3))
        assert np.all((z[:, 1] > 0.01) & (z[:, 1] < 0.20))
        assert np.all((z[:, 2] >= 20) & (z[:, 2] <= 35))
        assert np.all(np.diff(z[:, 0]) >= 0)
        numbers = until[1].split()
        bank = float(numbers[0])
        has = float(numbers[1]) == 1
        assert has == (key != "N2")
        slope = float(numbers[1 + int(has)])
        center = int(numbers[2 + int(has)])
        bench = int(numbers[3 + int(has)])
        assert center == 1 + ix % 2 and bench == (1 if key in ROUGH else 0) * 2 + center
        assert (slope > 0.01) == (center == 2)
        assert np.all(z[:, 0] > bank)
        results[key] = Record(
            survey(key, bank, slope), z, center, bench, bank, page, has
        )
    return results


def combine(methods, cases):
    scores = summary(methods)
    for name, center in (("mild", 1), ("steep", 2)):
        take = [k for k in methods if cases[k].center == center]
        if take:
            scores[name] = pooled(methods, take)
    for name, sign in (("supercritical", True), ("subcritical", False)):
        selected = {}
        for k, rule in methods.items():
            mask = (cases[k].froude() > 1.0) == sign
            if mask.any():
                selected[k] = {
                    m: {c: e[mask] for c, e in v.items()} for m, v in rule.items()
                }
        if selected:
            scores[name] = pooled(selected, list(selected))
    scores.pop("without_A1", None)
    return scores


def local(kind):
    data = parsed()
    parts = {}
    fits = {}
    cases = {}
    panels = {}
    drag = read("transfer")["fitted"]["exchange"]["drag"]
    for key, row in data.items():
        sec = row.sec
        z = row.data
        a, b = partition(z, kind)
        parts[key] = slice_info(z, a, b)
        if a.sum() < 8 or not b.any():
            continue
        audit, guarded = on_survey(sec, z[a])
        parts[key]["stock"] = audit
        if guarded is None:
            continue
        h, q, _ = z[a].T
        use = [(sec, h, q, sec.slope)]
        scores = {"guarded": score_card(guarded, sec, z[b])}
        if audit["stock"] != "ZeroDivisionError":
            stock, power = current(sec, z[a])
            scores["sturgeon"] = score_card(stock, sec, z[b])
            scores["power"] = score_card(power, sec, z[b])
        fits[key] = {}
        for mode in ("single", "divided", "wall", "exchange"):
            p = calibrate(use, mode, drag)
            fits[key][mode] = vars(p)
            scores[mode] = physical(sec, z[b], p, mode)
        panels[key] = scores
        cases[key] = Record(
            sec, z[b], row.center, row.bench, row.head, row.page, row.has_ceiling
        )
    report = combine(panels, cases)
    for name, supported in (("originally_supported", True), ("guard_recovered", False)):
        keys = [k for k, v in panels.items() if ("sturgeon" in v) == supported]
        if keys:
            report[name] = pooled(panels, keys)
    # Never pool different rows as a head-to-head comparison. Raw stock
    # scores remain in the originally_supported group and matching sites.
    for name, group in report.items():
        if name in panels:
            continue
        n = group["guarded"]["level_mm"]["n"]
        report[name] = {k: v for k, v in group.items() if v["level_mm"]["n"] == n}
    print(kind, short(report))
    save("newcastle-" + kind, {"partition": parts, "fits": fits, "scores": report})


def main():
    archive = {}
    for key, row in parsed().items():
        z = row.data
        fr = row.froude()
        archive[key] = {
            "source_page": row.page,
            "count": len(z),
            "main_width_m": MAIN,
            "side_width_m": SIDE,
            "step_m": row.head,
            "slope": row.sec.slope,
            "height_limit_supplied": row.has_ceiling,
            "center_type": row.center,
            "bench_type": row.bench,
            "temperature_range_C": [min(z[:, 2]), max(z[:, 2])],
            "froude_range": [min(fr), max(fr)],
            "above_one": int((fr > 1.0).sum()),
            "distinct_flows": len(np.unique(z[:, 1])),
        }
    save("newcastle", archive)
    print("supercritical", [v["above_one"] for v in archive.values()])
    for kind in ("high", "interior"):
        local(kind)


if __name__ == "__main__":
    main()
