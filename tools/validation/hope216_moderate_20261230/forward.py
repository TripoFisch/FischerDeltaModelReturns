"""Unchanged transfer to the three later seasons. No fitting on verification images."""

from datetime import datetime, timezone
from pathlib import Path
import sys
import numpy as np

from archives import BASE, MARGIN, STEP, TEST, read, emit, digest
from look import check_lock, catalogue
from series import training, recent
from spatial import train, infer, judge
from shapes import fit_cut, cutmaps
from california import ZONES


def freeze():
    items, receipts = catalogue(TEST)
    assert len(items) == 34
    marker = BASE / "frozen.json"
    if not marker.exists():
        assert "freeze" in sys.argv
        for p in (Path(sys.argv[3]) / "test").iterdir():
            assert p.name in (
                "catalog-2020.json",
                "catalog-2021.json",
                "catalog-2022.json",
            )
        emit(
            dict(
                locked=datetime.now(timezone.utc).isoformat(),
                training_end="2019-12-31",
                verification="2020-2022",
                primary="shelf50_contact",
                challenger="shelf0_contact",
                grid_catalog=receipts,
                source=[digest(p / "checks.json") for p in (MARGIN, STEP)],
                methods={
                    p.name: digest(p)
                    for p in BASE.iterdir()
                    if p.suffix in (".py", ".json", ".md") and p.name != "README.md"
                },
            ),
            "frozen",
        )
    check_lock(TEST)
    manifest = read(marker)
    assert manifest["grid_catalog"] == receipts
    assert manifest["source"] == [digest(p / "checks.json") for p in (MARGIN, STEP)]


NAMES = (
    "original",
    "static",
    "switch_block",
    "switch_combined",
    "two_frequency_routed_bank",
    "shelf50_direct",
    "shelf50_contact",
    "shelf0_contact",
)
TARGETS = ("shelf50_contact", "shelf0_contact")
MAIN = ("original", "static", "switch_block")


def forward(earlier, test, delta):
    assert max(earlier) < "2020"
    if test:
        assert min(test) > max(earlier)
    trained = fit_cut(earlier, "none")
    controls = train(earlier, "none")
    predictions = {}
    for d, r in test.items():
        stage = r["stage"] + delta
        methods = infer(controls, stage, r["discharge"])
        methods.update(cutmaps(trained, stage))
        predictions[d] = {k: methods[k] for k in NAMES}
    return judge(test, predictions)


def evaluate(cases):
    summary = dict(groups={}, comparisons={}, qualified=[], ordinary_better=[])
    for period in ("2020", "2021", "2022", "low", "moderate", "high", "all"):
        group = summary["groups"][period] = {}
        rows = {
            d: r
            for d, r in cases.items()
            if period == "all"
            or d[:4] == period
            or (period == "low" and r["q"] < 50.0)
            or (period == "moderate" and 50 <= r["q"] <= 500.0)
            or (period == "high" and r["q"] > 100.0)
        }
        group["days"] = len(rows)
        for sensor in ("qa", "spectral"):
            parts = [
                r["errors"][sensor] for r in rows.values() if sensor in r["errors"]
            ]
            group[sensor] = {
                a: np.array([v[a] for v in parts], dtype=int)
                .reshape(-1, 5)
                .sum(axis=0)
                .tolist()
                for a in NAMES
            }
    relevant = summary["groups"]
    eligible = (
        len(cases) >= 8
        and len({k[:4] for k in cases}) >= 2
        and relevant["moderate"]["days"] >= 2
    )
    broad = relevant["high"]["days"] > 0 and any(r["q"] > 500 for r in cases.values())
    summary.update(enough=eligible, broad=broad)
    for arm in TARGETS:
        passed = eligible and broad
        low = relevant["low"]["days"] >= 8
        contrast = summary["comparisons"][arm] = {}
        for sensor in ("qa", "spectral"):
            against = contrast[sensor] = {}
            for key in (*MAIN, "switch_combined", *TARGETS):
                if key == arm:
                    continue
                delta = {
                    d: r["errors"][sensor][key][4] - r["errors"][sensor][arm][4]
                    for d, r in cases.items()
                    if sensor in r["errors"]
                }
                if not delta:
                    passed = False
                    low = False
                    continue
                gains = list(delta.values())
                out = against[key] = dict(
                    changes=len(gains),
                    best=max(delta.items(), key=lambda x: x[1]),
                    worst=min(delta.items(), key=lambda x: x[1]),
                    won=sum(v > 0 for v in gains),
                    lost=sum(v < 0 for v in gains),
                    tie=sum(v == 0 for v in gains),
                    improved=sum(gains),
                    without_best=sum(gains) - max(gains),
                )
                if key in MAIN:
                    passed &= (
                        out["without_best"] > 0
                        and relevant["high"][sensor][arm][4]
                        <= relevant["high"][sensor][key][4]
                    )
                    low &= (
                        relevant["low"][sensor][arm][4]
                        < relevant["low"][sensor][key][4]
                    )
        if passed:
            summary["qualified"].append(arm)
        if low:
            summary["ordinary_better"].append(arm)
    return summary


def run():
    freeze()
    out = dict(
        locked=digest(BASE / "frozen.json"),
        source=digest(BASE / "test-sources.json"),
        columns=["valid", "wet", "false_wet", "false_dry", "wrong"],
        clocks={},
        tested_delta_m=[0.0, -0.12, 0.12],
    )
    for clock in ZONES:
        old = training(clock)
        test = recent(TEST, clock)
        assert not set(old) & set(test)
        group = out["clocks"][clock] = dict(
            training=sorted(old), testing=sorted(test), results={}
        )
        for delta in out["tested_delta_m"]:
            cases = forward(old, test, delta)
            result = group["results"][str(delta)] = evaluate(cases)
            if delta == 0:
                result["dates"] = cases
    return out


if __name__ == "__main__":
    if "freeze" in sys.argv:
        freeze()
        print(digest(BASE / "frozen.json"))
    else:
        r = run()
        for label, v in r["clocks"].items():
            m = v["results"]["0.0"]
            print(
                label,
                m["qualified"],
                m["ordinary_better"],
                {k: s["days"] for k, s in m["groups"].items()},
            )
            for op in ("qa", "spectral"):
                print(
                    op, {arm: vals[4] for arm, vals in m["groups"]["all"][op].items()}
                )
        emit(r, "verification")
