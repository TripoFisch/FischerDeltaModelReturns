"""Rebuild the overview and common-support checks from the released aggregates."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = (
    "reflection",
    "shadow",
    "sedlight",
    "redistribution",
    "instrument",
    "slip",
    "fetch",
    "windcells",
    "localwind",
)


def read(path):
    return json.loads(path.read_bytes())


def report():
    rows = {}
    restored = {}
    maximum = 0.0
    count = 0
    reference = read(ROOT.parent / "delta_heat_branches_20261230/levels.json")
    prior = reference["regions"]["all"]["mean"]
    for label in RUNS:
        raw = read(ROOT / (label + "-levels.json"))
        checks = read(ROOT / (label + "-checks.json"))
        assert set(raw["issues"]) == set(reference["issues"])
        scores = raw["regions"]["all"]["mean"]
        for k in ("base", "hold", "pair"):
            assert abs(scores[k] - prior[k]) < 1.0e-10
        for k, trial in checks.items():
            assert abs(scores[k] - trial["station"]) < 1.0e-10
            assert abs(scores[k + "_solver"] - trial["channel"]) < 1.0e-10
            assert trial["passes"] == all(trial["criteria"].values())
        rows[label] = checks[label]
        samples = pairs = 0
        for day, case in raw["issues"].items():
            meta = case["meta"]
            restore = meta["restored"]
            assert restore["peak_response_C"] == 0.0
            assert restored.setdefault(day, restore) == restore
            assert set(meta["ledgers"]) == set(checks)
            assert meta["supported_h"] == (332 if day == "11-19" else 334)
            for rec in meta["ledgers"].values():
                err = rec["budget"]["relative_error"]
                assert 0.0 <= err < 1e-7
                maximum = max(maximum, err)
                if label == "instrument":
                    assert rec["source"]["effect"]["restored"] == restore["array"]
            count += 1 if label == "instrument" else len(checks)
            for obs in case["metrics"]["all"].values():
                n = obs["base"]["n"]
                assert all(obs[m]["n"] == n for m in ["pair", "hold", *checks])
                pairs += 1
                samples += n
        assert (pairs, samples) == (39, 50345)
    assert count + len(restored) == 189
    print(f"Matched forecasts: {samples} observations, {pairs} site/launch pairs")
    print(f"{count + len(restored)} replays including {len(restored)} exact controls")
    print(f"Largest relative heat residual {maximum:.3g}")
    print(f"{'PRIMARY':16s} CHANNEL   STATION   PASSES")
    print(f"{'hold':16s} {prior['hold']:.5f}   {prior['hold']:.5f}")
    print(f"{'control':16s} {prior['base']:.5f}   {prior['pair']:.5f}")
    for key, row in rows.items():
        print(
            f"{key:16s} {row['channel']:.5f}   {row['station']:.5f}   {row['passes']}"
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    report()
